
import sys
import enum

from src.common import ENCODAGE, BUFFERSIZE, ACCEPTED_REQUEST


def send_request(type, message, target, connection):
    """To send proprely the message with his type"""

    request = f"{type}|{target}|{message}"

    try:
        connection.send(request.encode(ENCODAGE))
    
    except BrokenPipeError:
        print("Connection already stopped")
        connection.close()
        sys.exit()
    
    except OSError:
        print("Server already stopped")
        connection.close()
        sys.exit()


def receive_request(connection):
    """To receive and decode the message"""

    try:
        response = connection.recv(BUFFERSIZE).decode(ENCODAGE)
    except OSError:
        print("Server Stopped suddenly")
        connection.close()
        sys.exit()

    split_response = response.split("|")

    if split_response[0] == ACCEPTED_REQUEST:
        return [True, split_response[1], split_response[2]]

    else:
        return [False, split_response[1], split_response[2]]

