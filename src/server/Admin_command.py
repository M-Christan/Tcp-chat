
import threading
import os
import sys

from .utils import display_list, display_help, safe_send, get_info_on, disconnect_a_client, disconnect_all
from .database_management import save_client
from src.common import enter_password, enter_username, CLIENTS, SIMPLE_MESSAGE, SUPER_USER, SERVER, ALL

class AdminCommand(threading.Thread):

    def __init__(self):
        threading.Thread.__init__(self)

    def run(self):
        print("Super user started")
        global STATE
        while True:
            entry = input("> ")

            split_entry = entry.split(" ")

            if entry.upper().strip() == "LIST":
                display_list()
            
            elif entry.upper().strip() == "HELP":
                display_help()
            
            elif entry.upper().strip() == "CLEAR":
                os.system("cls" if os.name == "nt" else "clear")
            

            elif entry.upper().strip() == "CREATE":
                name = enter_username()
                password = enter_password()
                
                save_client(name, password)

            
            elif split_entry[0].upper().strip() == "SEND":
                if len(split_entry) == 1:
                    print("Missing one argument: the name of the target")
                    continue
                
                elif len(split_entry) > 2:
                    print(f"One name are required but {len(split_entry) - 1} were given")
                    continue

                else:
                    if split_entry[1] in CLIENTS:
                        msg = input("   Message > ")

                        safe_send(SIMPLE_MESSAGE, msg, split_entry[1], SUPER_USER)
                    
                    elif split_entry[1] == "*":
                        msg = input("   Message > ")

                        for client in CLIENTS:
                            safe_send(SIMPLE_MESSAGE, msg, client, SUPER_USER)
                    
                    else:
                        print("Client not found or already exited")
            

            elif split_entry[0].upper().strip() == "INFO":
                if len(split_entry) == 1:
                    print("Missing one argument: the name of the target")
                    continue
                
                elif len(split_entry) > 2:
                    print(f"One name are required but {len(split_entry) - 1} were given")
                    continue
                    
                else:
                    if split_entry[1] in CLIENTS:
                        get_info_on(split_entry[1])
                    
                    else:
                        print("Clients not found or already exited")

            
            elif split_entry[0].upper().strip() == "END":
                if len(split_entry) == 1:
                    print("Missing one argument: the name of the target")
                    continue
                
                elif len(split_entry) > 2:
                    print(f"One name are required but {len(split_entry) - 1} were given")
                    continue

                else:
                    if split_entry[1] in CLIENTS:
                        disconnect_a_client(split_entry[1])

                    elif split_entry[1].upper() == SERVER:
                        if not CLIENTS:
                            break
                        else:
                            print("Clients is running again")
                    
                    elif split_entry[1] == ALL:
                        disconnect_all()
                    
                    else:
                        print("Client not found or already exited")

        print("Press CTRL + C to finalize the disconnection")
        sys.exit()
