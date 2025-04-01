import socket
import re
import ollama
import time
from langchain.prompts import PromptTemplate
from langchain.llms import Ollama

from state_trakcer import StateTracker

# Configuration (replace with your actual values)
MUD_HOST = "127.0.0.1"
MUD_PORT = 8000
OLLAMA_MODEL = "gemma3:12b"
USERNAME = "Hello"
PASSWORD = "Hello"
TIMEOUT = 120

# Initialize StateTracker
state_trakcer = StateTracker()

# Initialize Langchain
olllama_llm = Ollama(model=OLLAMA_MODEL)

def connect_to_mud(host, port):
   """Connects to the MUD server."""
   try:
       mud_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
       mud_socket.settimeout(TIMEOUT) # Set the timeout
       mud_socket.connect((host, port))
       print(f"Connected to MUD at {host}:{port}")
       return mud_socket
   except socket.error as e:
       print(f"Error connecting to MUD: {e}")
       return None


def parse_mud_response(response):
   """Parses the MUD response and extracts relevant information."""
   lines = response.splitlines()
   if len(lines) >= 2:
       room_name = lines[0].strip()
       room_description = lines[1].strip()
       return {"room_name": room_name, "room_description": room_description}
   else:
       return {}


def get_llm_response(prompt):
   """Sends a prompt to the LLM and returns the response."""
   try:
       response = ollama_llm(prompt)
       return response.strip()
   except Exception as e:
       print(f"Error calling LLM: {e}")
       return None


def main():
   """Main function to connect, interact, and parse."""
   mud_socket = connect_to_mud(MUD_HOST, MUD_PORT)
   if not mud_socket:
       return

   try:
       # Login sequence
       mud_socket.sendall(b"hello\n")

       # Wait for "By what name do you wish to be known?"
       while True:
           try:
               response = mud_socket.recv(1024).decode('latin-1')
               print(f"Received: {response}")
               if "By what name do you wish to be known?" in response:
                   print("Found username prompt.")
                   mud_socket.sendall(USERNAME.encode() + b"\n")
                   time.sleep(1)
                   break
               print("Waiting for username prompt...")
               time.sleep(1) # Wait a bit before checking again
           except socket.timeout:
               print("Timeout waiting for username prompt. Exiting.")
               return

       # Wait for "Password:"
       while True:
           try:
               response = mud_socket.recv(1024).decode('latin-1')
               print(f"Received: {response}")
               if "Password:" in response:
                   print("Found password prompt.")
                   mud_socket.sendall(PASSWORD.encode() + b"\n")
                   time.sleep(1)
                   break
               print("Waiting for password prompt...")
               time.sleep(1) # Wait a bit before checking again
           except socket.timeout:
               print("Timeout waiting for password prompt. Exiting.")
               return

       # Get initial room description
       response = mud_socket.recv(1024).decode('latin-1')
       parsed_response = parse_mud_response(response)
       state_trakcer.update_location(parsed_response["room_name"])

       while True:
           # Construct prompt with state information
           prompt_template = """You are an agent in a MUD game.
           Your current location is: {location}.
           Your health is: {health}.
           Your inventory is: {inventory}.
           The current room description is: {room_description}.
           What should you do? Respond with your command."""

           prompt = PromptTemplate(
               template=prompt_template,
               input_values={
                   "location": state_trakcer.location,
                   "health": state_trakcer.health,
                   "inventory": state_trakcer.inventory,
                   "room_description": parsed_response["room_description"]
               }
           )

           llm_response = get_llm_response(prompt.template)

           if llm_response:
               print(f"LLM Response: {llm_response}")
               mud_socket.sendall(llm_response.encode() + b"\n")
           else:
               print("No LLM response.")

           # Receive next response from MUD
           response = mud_socket.recv(1024).decode('latin-1')
           parsed_response = parse_mud_response(response)
           if parsed_response:
               state_trakcer.update_location(parsed_response["room_name"])

   except socket.timeout:
       print("Connection timed out. Closing connection.")
       try:
           mud_socket.close()
       except:
           pass
   finally:
       try:
           mud_socket.close()
       except:
           pass


if __name__ == "__main__":
   main()
