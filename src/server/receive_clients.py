
import time

from src.common import BUFFERSIZE, ENCODAGE, CLIENTS, REQUEST_ERROR, REGISTER, ACCEPTED_REQUEST, CONNECT_ACCOUNT, FAIL_CONNECTION, SERVER, LOGIN, NOW
from .database_management import verify_name, save_client, verify_account
from .utils import analyze_message

def receive_client(connection):
    """To manage the connection of a new client"""

    request = connection.recv(BUFFERSIZE).decode(ENCODAGE)
    message = analyze_message(request)

    name = ""
    reception = True
    type = ""

    if message[1] == SERVER:
        if message[0] == LOGIN:
            type = "TEMPORARY"
            name = message[2]
            name_used = 0
            
            if name in CLIENTS or verify_name(name):
                name_used = 1

            if name_used:
                new_name = name + time.strftime("%S")
                connection.send(f"{REQUEST_ERROR}|{SERVER}|Name {name} already used, changed by {new_name}".encode(ENCODAGE))
                name = new_name
            
            else:
                connection.send(f"{ACCEPTED_REQUEST}|{SERVER}|Connection accepted".encode(ENCODAGE))

        elif message[0] == REGISTER:
            name = message[2]
            password = message[3]
            type = "PERMANENT"

            name_used = verify_name(name)

            if name_used or name in CLIENTS:
                new_name = name + time.strftime("%S")
                connection.send(f"{REQUEST_ERROR}|{SERVER}|Name {name} already used, changed by {new_name}".encode(ENCODAGE))
                name = new_name

            else:
                connection.send(f"{ACCEPTED_REQUEST}|{SERVER}|Account registered successfully".encode(ENCODAGE))
                print(f"\r- [{NOW}] Account {name} registered into database\n> ", end="")

            save_client(name, password)

        elif message[0] == CONNECT_ACCOUNT:
            name = message[2]
            password = message[3]
            type = "PERMANENT"
            
            account_exist = verify_account(name, password)

            if account_exist and name not in CLIENTS:
                connection.send(f"{ACCEPTED_REQUEST}|{SERVER}|Connection accepted".encode(ENCODAGE))
                print(f"\r- [{NOW}] Account {name} connected successfully\n> ", end="")
            
            elif account_exist and name in CLIENTS:
                connection.send(f"{FAIL_CONNECTION}|{SERVER}|Someone already connected to the account".encode(ENCODAGE))
                print(f"\r- [{NOW}] {name} tried to connect into an swamped account\n> ", end="")
                reception = False

            else:
                connection.send(f"{FAIL_CONNECTION}|{SERVER}|Invalid credentials".encode(ENCODAGE))
                print(f"\r- Connection failed by {name}\n> ", end="")
                reception = False

    return [reception, type, name]
