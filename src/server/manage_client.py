
import threading

from src.common import BUFFERSIZE, ENCODAGE, MYLOCK, CLIENTS, SERVER, ALL, LOGOUT, REASON1, GET_INFO, GET_LIST, HELP_REQUEST
from .utils import analyze_message, share_message, handle_logout, handle_list, handle_help, handle_private, handle_whoami


class ManageClient(threading.Thread):
    """The thread to manage the connection of all the client"""

    def __init__(self, connection, username):
        threading.Thread.__init__(self)
        self.connection = connection
        self.username = username
    
    def run(self):
        while True:
            try:
                msgclient = self.connection.recv(BUFFERSIZE).decode(ENCODAGE)

            except ConnectionResetError:
                print(f"\rClient {self.username} stopped suddenly the connection\n> ", end="")
                with MYLOCK:
                    CLIENTS.pop(self.username, None)
                break

            message = analyze_message(msgclient)

            if len(message) < 3:
                print(f"\rCLient {self.username} stopped suddenly the connection\n> ", end="")
                self.connection.close()
                with MYLOCK:
                    CLIENTS.pop(self.username, None)
                break

            if message[1] == ALL:
                share_message(message, self.username)

            elif message[1] == SERVER:
                if message[0] == LOGOUT:
                    handle_logout(self.username, self.connection, REASON1)
                    break
            
                elif message[0] == GET_LIST:
                    handle_list(self.username)

                elif message[0] == GET_INFO:
                    handle_whoami(self.username)

                elif message[0] == HELP_REQUEST:
                    handle_help(self.username)

            else:
                handle_private(message, self.username)
