
import socket
import sys
import os

from src.common import SERVER, NOW, HOST, PORT, MYLOCK, CLIENTS, SIMPLE_MESSAGE

from src.server import safe_send
from src.server import ManageClient, AdminCommand
from src.server import receive_client

def main(mysocket):
    """Main function"""

    connection, address = mysocket.accept()

    unfolding = receive_client(connection)

    if unfolding[0]:
        with MYLOCK:
            CLIENTS[unfolding[2]] = {}

            CLIENTS[unfolding[2]]["connection"] = connection
            CLIENTS[unfolding[2]]["address"] = address
            CLIENTS[unfolding[2]]["type"] = unfolding[1]

            Client_thread = ManageClient(connection, unfolding[2])
            Client_thread.start()

            thread_name = Client_thread.name
            CLIENTS[unfolding[2]]["thread_name"] = thread_name

        print(f"\r- [{NOW}] Client {unfolding[2]} connected, IP address {address[0]}, port {address[1]}\n> ", end="")

        with MYLOCK:
            for username in CLIENTS:
                if username != unfolding[2]:
                    safe_send(SIMPLE_MESSAGE, f"{unfolding[2]} connected", username, SERVER)

        
if __name__ == "__main__":

    try:
        mysocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        mysocket.bind((HOST, PORT))
        os.system("cls" if os.name == "nt" else "clear")
        print(f"\r- [{NOW}]: Server started")

        mysocket.listen()
    
    except OSError:
        print("The port is already used by another program")
        sys.exit()

    Server = AdminCommand()
    Server.start()
    while True:
        main(mysocket)
        """try:
            main(mysocket)
        
        except KeyboardInterrupt:
            if not CLIENTS:
                mysocket.close()
                sys.exit()
            
            else:
                print("\rClient is running again, Server can't be stopped\n> ", end="")
                continue
        
        except Exception as e:
            print(f"\rAn error occured: {e}")
            mysocket.close()
            sys.exit()"""
