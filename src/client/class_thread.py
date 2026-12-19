
import threading
import sys
import enum
import os

from src.common import BUFFERSIZE, ENCODAGE, ACCEPTED_LOGOUT_REQUEST, SIMPLE_MESSAGE, NOW, PRIVATE_MESSAGE, LOGOUT, GET_LIST, SERVER, GET_INFO, HELP_REQUEST, REASON1, REASON2
from .utils import send_request

STATE = False

class Reception(threading.Thread):
    """A Thread class to manage the reception of the message"""

    def __init__(self, connection):
        threading.Thread.__init__(self)
        self.connection = connection
    
    def run(self):
        global STATE
        while True:
            try:
                msgserver = self.connection.recv(BUFFERSIZE).decode(ENCODAGE)
            
            except OSError:
                print("Server stopped suddenly")
                self.connection.close()
                sys.exit()

            split_message = msgserver.split("|")

            if split_message[0] == ACCEPTED_LOGOUT_REQUEST:
                STATE = True
                self.connection.close()
                
                if split_message[2] == REASON1:
                    print("\rPress Entry to achieve the disconnection")
                
                elif split_message[2] == REASON2:
                    print("\rYou've been forced by the server to disconnect, press Entry to achieve the disconnection")
                
                print("\rNB: The message or request you type won't be sent\n> ", end="")

                sys.exit()

            elif split_message[0] == SIMPLE_MESSAGE:
                msg = "|".join(split_message[2:])
                to_print = f"\r[{NOW}] {split_message[0]}({split_message[1]}): {msg}"
                print(f"{to_print}\n\n[{SIMPLE_MESSAGE}(You)] > ", end="")
            
            elif split_message[0] == PRIVATE_MESSAGE:
                msg = "|".join(split_message[2:])
                to_print = f"\r[{NOW}] {split_message[0]}({split_message[1]}): {msg}"
                print(f"{to_print}\n\n[{SIMPLE_MESSAGE}(You)] > ", end="")


class Emission(threading.Thread):
    """A Thread class to manage the emission of the message"""

    def __init__(self, connection):
        threading.Thread.__init__(self)
        self.connection = connection
    
    def run(self):
        while True:
            print()
            msgclient = input(f"[MESSAGE(You)] > ")

            if STATE:
                self.connection.close()
                sys.exit()

            split_msg = msgclient.split()

            if not msgclient:
                print("Message cannot be empty")
                continue

            if msgclient.upper().strip() == "\\CLEAR":
                os.system("cls" if os.name == "nt" else "clear")
                continue

            if msgclient.upper().strip() == "\\END":
                send_request(LOGOUT, "Disconnect", "SERVER", self.connection)
                continue
            
            if msgclient.upper().strip() == "\\LIST":
                send_request(GET_LIST, "Clients connected", SERVER, self.connection)
                continue
        
            if msgclient.upper().strip() == "\\WHOAMI":
                send_request(GET_INFO, "Information of connection", SERVER, self.connection)
                continue

            if msgclient.upper().strip() == "\\HELP":
                send_request(HELP_REQUEST, "Help command", SERVER, self.connection)
                continue
        
            if split_msg[0].upper().strip() == "\\PRIVATE":
                if len(split_msg) == 1:
                    print("Missing an argument, the name of the client")
                    continue
                
                elif len(split_msg) > 2:
                    print("One argument is required but two were given")
                    continue

                else:
                    private_message = input("  [message] > ")
                    if not private_message:
                        print("Message can't be empty")
                        continue
                    send_request(PRIVATE_MESSAGE, private_message, split_msg[1], self.connection)
                    continue

            send_request(SIMPLE_MESSAGE, msgclient, "*", self.connection)
