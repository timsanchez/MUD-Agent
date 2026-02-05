import socket
import re
import ollama
import time
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama
from state_tracker import StateTracker

# Configuration (replace with your actual values)
MUD_HOST = "127.0.0.1"
MUD_PORT = 8000
OLLAMA_MODEL = "hello"
USERNAME = "Hello"
PASSWORD = "Hello"
TIMEOUT = 120

# Initialize StateTracker
state_tracker = StateTracker()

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
    """Parses the MUD response and extracts relevant information based on categories.

    Categories:
    - Room Information (name, description)
    - Command Responses (feedback from actions)
    - Environment Information (weather, time, events)
    - Combat Information (hits, misses, damage)
    - System Messages (errors, notifications)
    """
    parsed_data = {
        "type": None,
        "content": {},
        "raw_text": response
    }
    lines = response.splitlines()

    # Skip empty responses
    if not lines or all(not line.strip() for line in lines):
        parsed_data["type"] = "empty"
        return parsed_data

    # Try to identify the type of response based on patterns

    # Check for room information (typically starts with a room name followed by description)
    if len(lines) >= 2 and not lines[0].startswith(('You ', 'Someone ', '>')):
        parsed_data["type"] = "room"
        parsed_data["content"] = {
            "room_name": lines[0].strip(),
            "room_description": "",
            "exits": []
        }

        # Process description and look for exits
        description = []
        for line in lines[1:]:
            line = line.strip()
            if line.lower().startswith(("obvious exits:", "exits:")):
                exits = line.split(":")[1].strip()
                parsed_data["content"]["exits"] = [exit.strip() for exit in exits.split()]
            elif line:  # Only add non-empty lines
                description.append(line)

        parsed_data["content"]["room_description"] = " ".join(description)

    # Check for combat information
    elif any(combat_term in response.lower() for combat_term in ['hits', 'misses', 'attacks', 'damage']):
        parsed_data["type"] = "combat"
        parsed_data["content"] = {
            "combat_text": response.strip(),
            "is_hit": 'hits' in response.lower(),
            "is_miss": 'misses' in response.lower()
        }

    # Check for command responses (typically start with "You" or contain command feedback)
    elif response.strip().startswith(("You ", "Someone ")):
        parsed_data["type"] = "command_response"
        parsed_data["content"] = {
            "action_result": response.strip()
        }

    # Check for system messages
    elif response.startswith(">") or any(error_term in response.lower() for error_term in ['error', 'cannot', 'invalid']):
        parsed_data["type"] = "system"
        parsed_data["content"] = {
            "message": response.strip()
        }

    # Environment information (catch-all for other types of information)
    else:
        parsed_data["type"] = "environment"
        parsed_data["content"] = {
            "description": response.strip()
        }

    return parsed_data


def get_llm_response(prompt):
  """Sends a prompt to the LLM and returns the response."""
  try:
      response = olllama_llm.invoke(prompt)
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
      #state_tracker.update_location(parsed_response["room_name"])

      while True:
          # Construct prompt with state information
          prompt_template = f"You are an agent in a MUD game. The current room description is: {response}. What should you do? Respond with your command."


          prompt = PromptTemplate(
              template=prompt_template,
              input_values={
                  #"location": state_tracker.location,
                  #"health": state_tracker.health,
                  #"inventory": state_tracker.inventory,
                  "response": response
              }
          )

          #print("The prompt is: \n", prompt + "\n")

          llm_response = get_llm_response(prompt.template)

          if llm_response:
              print(f"LLM Response: {llm_response}")
              mud_socket.sendall(llm_response.encode() + b"\n")
          else:
              print("No LLM response.")

          # Receive next response from MUD
          response = mud_socket.recv(1024).decode('latin-1')
          print("    Response: \n", response)
          parsed_response = parse_mud_response(response)
          #if parsed_response:
              #print(f"Parsed Response: {parsed_response}\n\n")
              #state_tracker.update_location(parsed_response["room_name"])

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
