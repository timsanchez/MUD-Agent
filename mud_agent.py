import socket
import re
import ollama
import time

# Configuration (replace with your actual values)
MUD_HOST = "127.0.0.1"
MUD_PORT = 8000
OLLAMA_MODEL = "gemma3:12b"  # Or your preferred Ollama model
USERNAME = "Gemmabot"
PASSWORD = "Gemmabot"
TIMEOUT = 120  # Timeout in seconds


def connect_to_mud(host, port):
    """Connects to the MUD server."""
    try:
        mud_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        mud_socket.settimeout(TIMEOUT)  # Set the timeout
        mud_socket.connect((host, port))
        print(f"Connected to MUD at {host}:{port}")
        return mud_socket
    except socket.error as e:
        print(f"Error connecting to MUD: {e}")
        return None


def parse_mud_response(response):
    """Parses the MUD response and extracts relevant information."""
    # This is a placeholder. Implement more sophisticated parsing logic here.
    room_description_match = re.search(r"Room: (.*)", response)
    if room_description_match:
        room_description = room_description_match.group(1)
        return {"room_description": room_description}
    else:
        return {}


def get_llm_response(prompt):
    """Sends a prompt to the LLM and returns the response."""
    try:
        response = ollama.generate(model=OLLAMA_MODEL, prompt=prompt)
        return response.response.strip()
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
        response = mud_socket.recv(1024).decode()
        print(f"Received: {response}\n\n")

        if """
THIS IS A MUD BASED ON.....

                                ROM Version 2.4 beta

              Original DikumUD by Hans Staerfeldt, Katja Nyboe,
              Tom Madsen, Michael Seifert, and Sebastian Hammer
              Based on MERC 2.1 code by Hatchet, Furey, and Kahn
              ROM 2.4 copyright (c) 1993-1998 Russ Taylor

Please note that this MUD is still in very early stages of development.
But feel free to take a look around. If there are any problems, please
tosse me an email at supermrtim [at] hotmail [dot] com.

By what name do you wish to be known?""" in response:
            mud_socket.sendall(USERNAME.encode() + b"\n")
            response = mud_socket.recv(1024).decode()
            print(f"Received: {response}")

        if "Password:" in response:
            mud_socket.sendall(PASSWORD.encode() + b"\n")
            response = mud_socket.recv(1024).decode()
            print(f"Received: {response}")

        # Main interaction loop
        response = mud_socket.recv(1024).decode()
        print(f"Received: {response}")

        parsed_response = parse_mud_response(response)
        print(f"Parsed Response: {parsed_response}")

        # Example: Send a prompt to the LLM based on the parsed response
        prompt = f"You are an agent in a MUD game. The current room description is: {parsed_response.get('room_description', 'Unknown')}. What should you do?"
        llm_response = get_llm_response(prompt)

        if llm_response:
            print(f"LLM Response: {llm_response}")
            mud_socket.sendall(llm_response.encode() + b"\n")  # Send LLM's suggestion to MUD
        else:
            print("No LLM response.")

    except socket.timeout:
        print("Connection timed out. Closing connection.")
        try:
            mud_socket.close()
        except:
            pass
        return

    finally:
        try:
            mud_socket.close()
        except:
            pass


if __name__ == "__main__":
    main()
