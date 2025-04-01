import socket
import re
import openai

# Configuration (replace with your actual values)
MUD_HOST = "your_mud_host"
MUD_PORT = 12345
OPENAI_API_KEY = "your_openai_api_key"

# Set OpenAI API key
openai.api_key = OPENAI_API_KEY

def connect_to_mud(host, port):
    """Connects to the MUD server."""
    try:
        mud_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        mud_socket.connect((host, port))
        print(f"Connected to MUD at {host}:{port}")
        return mud_socket
    except socket.error as e:
        print(f"Error connecting to MUD: {e}")
        return None

def parse_mud_response(response):
    """Parses the MUD response and extracts relevant information."""
    # This is a placeholder.  Implement more sophisticated parsing logic here.
    room_description_match = re.search(r"Room: (.*)", response)
    if room_description_match:
        room_description = room_description_match.group(1)
        return {"room_description": room_description}
    else:
        return {}

def get_llm_response(prompt):
    """Sends a prompt to the LLM and returns the response."""
    try:
        completion = openai.Completion.create(
            engine="text-davinci-003",  # Or your preferred engine
            prompt=prompt,
            max_tokens=150,
            n=1,
            stop=None,
            temperature=0.7,
        )
        response = completion.choices[0].text.strip()
        return response
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return None

def main():
    """Main function to connect, interact, and parse."""
    mud_socket = connect_to_mud(MUD_HOST, MUD_PORT)
    if not mud_socket:
        return

    mud_socket.sendall(b"hello\n") # Send initial command

    response = mud_socket.recv(1024).decode()
    print(f"Received: {response}")

    parsed_response = parse_mud_response(response)
    print(f"Parsed Response: {parsed_response}")

    # Example:  Send a prompt to the LLM based on the parsed response
    prompt = f"You are an agent in a MUD game. The current room description is: {parsed_response.get('room_description', 'Unknown')}. What should you do?"
    llm_response = get_llm_response(prompt)

    if llm_response:
        print(f"LLM Response: {llm_response}")
        mud_socket.sendall(llm_response.encode() + b"\n") # Send LLM's suggestion to MUD
    else:
        print("No LLM response.")

    mud_socket.close()

if __name__ == "__main__":
    main()
