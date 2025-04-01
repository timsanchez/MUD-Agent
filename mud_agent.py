import socket
import re
import ollama
import time

# Configuration (replace with your actual values)
MUD_HOST = "127.0.0.1"
MUD_PORT = 8000
OLLAMA_MODEL = "gemma3:12b" 
USERNAME = "Hello"
PASSWORD = "Hello"
TIMEOUT = 120 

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
        #mud_socket.sendall(b"hello\n")

        # Wait for "By what name do you wish to be known?"
        while True:
            try:
                response = mud_socket.recv(1024).decode('latin-1')  # Changed encoding here
                print(f"Received: {response}")
                if "By what name do you wish to be known?" in response:
                    print("Found username prompt.")
                    mud_socket.sendall(USERNAME.encode() + b"\n")
                    time.sleep(1)
                    break
                print("Waiting for username prompt...")
                time.sleep(1)  # Wait a bit before checking again
            except socket.timeout:
                print("Timeout waiting for username prompt. Exiting.")
                return

        # Wait for "Password:"
        while True:
            try:
                response = mud_socket.recv(1024).decode('latin-1')  # Changed encoding here
                print(f"Received: {response}")
                if "Password:" in response:
                    print("Found password prompt.")
                    mud_socket.sendall(PASSWORD.encode() + b"\n")
                    time.sleep(1)
                    break
                print("Waiting for password prompt...")
                time.sleep(1)  # Wait a bit before checking again
            except socket.timeout:
                print("Timeout waiting for password prompt. Exiting.")
                return
        """
        # Wait for "Reconnect"
        while True:
            try:
                response = mud_socket.recv(1024).decode('latin-1')  # Changed encoding here
                print(f"Received: {response}")
                if "Reconnecting. Type replay to see missed tells." in response:
                    print("Found reconnect prompt.")
                    mud_socket.sendall(b"\n")
                    time.sleep(1)
                    break
                print("Waiting for continue prompt...")
                time.sleep(1)  # Wait a bit before checking again
            except socket.timeout:
                print("Timeout waiting for reconnect prompt. Exiting.")
                return
       """

        # [Hit Return to continue]
        while True:
            try:
                response = mud_socket.recv(1024).decode('latin-1')  # Changed encoding here
                print(f"Received: {response}")
                if "[Hit Return to continue]" in response:
                    print("Found password prompt.")
                    mud_socket.sendall(b"\n")
                    time.sleep(1)
                    break
                print("Waiting for continue prompt...")
                time.sleep(1)  # Wait a bit before checking again
            except socket.timeout:
                print("Timeout waiting for continue prompt. Exiting.")
                return
        counter = 0
        while True & counter < 10:
            # Main interaction loop
            response = mud_socket.recv(1024).decode('latin-1')  # Changed encoding here
            print(f"Main interaction loop response. Received: {response}")

            parsed_response = parse_mud_response(response)
            print(f"Parsed Response: {parsed_response}")

            # Example: Send a prompt to the LLM based on the parsed response
            prompt = f"You are an agent in a MUD game. The current room description is: {response}. What should you do? Respond with your command."
            llm_response = get_llm_response(prompt)

            if llm_response:
                print(f"LLM Response: {llm_response}")
                mud_socket.sendall(llm_response.encode() + b"\n")  # Send LLM's suggestion to MUD
            else:
                print("No LLM response.")
            counter += 1
            time.sleep(1)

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
