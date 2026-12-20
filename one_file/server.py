
import socket
import threading
import os
import sys
import hashlib
import sqlite3
import time
import enum
import json


class shutdown(enum.Enum):
    REASON1 = "DISCONNECT"
    REASON2 = "FORCE"
    REASON3 = "UNKNOWN"

REASON1 = shutdown.REASON1.value
REASON2 = shutdown.REASON2.value
REASON3 = shutdown.REASON3.value


class Request(enum.Enum):
    LOGIN_REQUEST = "SYN"
    LOGOUT_REQUEST = "FIN"
    ACCEPTED_LOGOUT_REQUEST = "ACK-FIN"
    SIMPLE_MESSAGE = "MESSAGE"
    PRIVATE_MESSAGE = "PRIVATE"
    GET_LIST = "LIST"
    GET_INFO = "WHOAMI"
    ACCEPTED_REQUEST = "ACK"
    HELP_REQUEST = "HELP"
    REGISTER_ACCOUNT = "REGISTER"
    CONNECT_ACCOUNT = "CONNECT"
    LOGOUT_RESPONSE_REQUEST = "ACK-FIN"
    REQUEST_ERROR = "ERR"
    FAIL_CONNECTION = "FAIL"

LOGOUT = Request.LOGOUT_REQUEST.value
LOGIN = Request.LOGIN_REQUEST.value
SIMPLE_MESSAGE = Request.SIMPLE_MESSAGE.value
ACCEPTED_LOGOUT_REQUEST = Request.ACCEPTED_LOGOUT_REQUEST.value
GET_LIST = Request.GET_LIST.value
GET_INFO = Request.GET_INFO.value
PRIVATE_MESSAGE = Request.PRIVATE_MESSAGE.value
ACCEPTED_REQUEST = Request.ACCEPTED_REQUEST.value
HELP_REQUEST = Request.HELP_REQUEST.value
REGISTER = Request.REGISTER_ACCOUNT.value
CONNECT_ACCOUNT = Request.CONNECT_ACCOUNT.value
LOGOUT_RESPONSE_REQUEST = Request.LOGOUT_RESPONSE_REQUEST.value
REQUEST_ERROR = Request.REQUEST_ERROR.value
FAIL_CONNECTION = Request.FAIL_CONNECTION.value


with open("src/common/config.json", "r", encoding="utf8") as file:
    configuration = json.load(file)
BUFFERSIZE = configuration["BUFFERSIZE"]
HOST = configuration["HOST"]
PORT = configuration["PORT"]
ENCODAGE = configuration["ENCODAGE"]

NOW = time.strftime("%H:%M:%S")

SERVER = "SERVER"
ALL = "*"
SUPER_USER = "SUPER USER"

MYLOCK = threading.Lock()

CLIENTS = {}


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


def save_client(name, password):
    """To register the client account into database"""

    connector = None

    try:
        connector = sqlite3.connect("database/database.db")
        cursor = connector.cursor()

        password = hashlib.sha256(password.encode())

        new_client = (cursor.lastrowid, name, password.hexdigest())

        cursor.execute("INSERT INTO Client_Authentification VALUES (?, ?, ?)", new_client)

        connector.commit()
    
    except Exception as e:
        print(f"\rAn error occured about database: {e}\n> ", end="")
        connector.rollback()
    
    finally:
        connector.close()


def verify_name(name):
    """To verify if a client name already exists into database"""

    name_used = 0
    connector = None

    try:
        connector = sqlite3.connect("database/database.db")
        cursor = connector.cursor()

        request = cursor.execute("SELECT * FROM Client_Authentification")

        for row in request.fetchall():
            if row[1] == name:
                name_used = 1

    except Exception as e:
        print(f"\rAn error occured about database: {e}\n> ", end="")
        connector.rollback()
    
    finally:
        connector.close()
        return name_used


def verify_account(name, password):
    """To verify if the username and the password's user match with those into database"""

    account_exist = 0
    connector = None

    try:
        connector = sqlite3.connect("database/database.db")
        cursor = connector.cursor()

        password = hashlib.sha256(password.encode())

        request = cursor.execute("SELECT * FROM Client_Authentification")

        for row in request.fetchall():
            if row[1] == name and row[2] == password.hexdigest():
                account_exist = 1

    except Exception as e:
        print(f"\rAn error occured about database: {e}\n> ", end="")
        connector.rollback()
    
    finally:
        connector.close()
        return account_exist


def safe_send(type, data, target, sender):
    try:
        CLIENTS[target]["connection"].send(f"{type}|{sender}|{data}".encode("utf8"))
    
    except ConnectionResetError:
        print(f"\rClient {target} already stopped\n> ", end="")
        with MYLOCK:
            if target in CLIENTS:
                CLIENTS.pop(target)

    except Exception as e:
        print(f"\r\rAn error occured {e}\n> ", end="")


def get_info_on(name):
    address = CLIENTS[name]["address"]

    info_to_print = f"\n+------------------------+\n|          INFO          |\n+:----------------------:+\n"
    info_to_print += f"| Name: {name}" + " "*(17-len(name)) + "|\n"
    info_to_print += f"| HOST: {address[0]}" + " "*8 + "|\n"
    info_to_print += f"| PORT: {address[1]}" + " "*(17-len(str(address[1]))) + "|\n"
    info_to_print += f"| TYPE: {CLIENTS[name]['type']}" + " "*(17-len(CLIENTS[name]["type"])) + "|\n"
    info_to_print += "+------------------------+"

    print(info_to_print)


def disconnect_all():
    with MYLOCK:
        for username in CLIENTS:
            safe_send(LOGOUT_RESPONSE_REQUEST, REASON2, username, SERVER)

    print("All clients have been diconnected")


def disconnect_a_client(name):
    safe_send(LOGOUT_RESPONSE_REQUEST, REASON2, name, SERVER)

    with MYLOCK:
        for username in CLIENTS:
            if username != name:
                safe_send(SIMPLE_MESSAGE, f"{name} forced to disconnect", username, SERVER)

    CLIENTS[name]["connection"].close()
    print(f"\r- [{NOW}] {name} disconnected")
    with MYLOCK:
        CLIENTS.pop(name, None)


def display_list():

    list_to_print = f"+-------------------------+------------+\n|    CLIENTS CONNECTED    |    TYPE    |\n+:-----------------------:+:----------:+\n"

    if not CLIENTS:
        list_to_print += "|                         |            |\n"
        list_to_print += "+-------------------------+------------+"

        print(list_to_print)

    else:
        with MYLOCK:
            for username in CLIENTS:
                to_add = "| " + username + " "*(24-len(username)) + f"| {CLIENTS[username]['type']}  |\n"
                list_to_print += to_add
        list_to_print += "+-------------------------+------------+"

        print(list_to_print)


def display_help():
    help_command = f"+---------------------+---------------------------------------+\n"
    help_command += "|       COMMAND       |                 USAGE                 |\n"
    help_command += "|:-------------------:+:-------------------------------------:|\n"
    help_command += "| LIST                | Get a list of connected clients       |\n"
    help_command += "| HELP                | Display the complete list of commands |\n"
    help_command += "| CLEAR               | Clear the terminal screen             |\n"
    help_command += "| CREATE              | To create an account into database    |\n"
    help_command += "| INFO <client>       | Get information about <client>        |\n"
    help_command += "| SEND <client>       | To send a message to <client>         |\n"
    help_command += "| END SERVER          | Disconnect from the server            |\n"
    help_command += "| END <client>        | To end the connection of <client>     |\n"
    help_command += "+---------------------+---------------------------------------+"

    print(help_command)


def handle_logout(name, connection, reason):

    safe_send(LOGOUT_RESPONSE_REQUEST, reason, name, SERVER)

    with MYLOCK:
        for username in CLIENTS:
            if username != name:
                    safe_send(SIMPLE_MESSAGE, f"{name} disconnected", username, SERVER)

    connection.close()
    print(f"\r- [{NOW}] {name} disconnected\n> ", end="")
    with MYLOCK:
        CLIENTS.pop(name, None)


def share_message(message, name):
    msg = "|".join(message[2:])

    print(f"\r> [{NOW}] {message[0]}({name})->({message[1]}): {msg}\n> ", end="")

    with MYLOCK:
        for username in CLIENTS:
            if username != name:
                safe_send(SIMPLE_MESSAGE, msg, username, name)


def handle_private(message, name):
    if message[1].upper() == SERVER:
        msg = "|".join(message[2:])
        print(f"\r- [{NOW}] {name} send a private message to {message[1]}\n> ", end="")
        print(f"\r- [{NOW}] {message[0]}({name})->({message[1]}): {msg}\n> ", end="")

    elif message[1] not in CLIENTS:
        print(f"\r- [{NOW}] {name} want to send a message to private message to a not connected client : {message[1]}\n> ", end="")
        safe_send(SIMPLE_MESSAGE, f"Client {message[1]} not found or disconnected", name, SERVER)
                
    else:
        msg = "|".join(message[2:])
        safe_send(message[0], msg, message[1], name)
        safe_send(SIMPLE_MESSAGE, "Message sent successfully", name, SERVER)

        print(f"\r- [{NOW}] {name} send a private message to {message[1]}\n> ", end="")
        print(f"\r> [{NOW}] {message[0]}({name})->({message[1]}): {msg}\n> ", end="")


def handle_help(name):
    help_command = f"\n+---------------------+---------------------------------------+\n"
    help_command += "|       COMMAND       |                 USAGE                 |\n"
    help_command += "|:-------------------:+:-------------------------------------:|\n"
    help_command += "| \\LIST               | Get a list of connected clients       |\n"
    help_command += "| \\WHOAMI             | Get information about user            |\n"
    help_command += "| \\HELP               | Display the complete list of commands |\n"
    help_command += "| \\CLEAR              | Clear the terminal screen             |\n"
    help_command += "| \\END                | Disconnect from the server            |\n"
    help_command += "| \\PRIVATE <client>   | Send private message to <client>      |\n"
    help_command += "+---------------------+---------------------------------------+"

    safe_send(SIMPLE_MESSAGE, help_command, name, SERVER)
    print(f"\r- [{NOW}] {name} ask the help for the command\n> ", end="")



def handle_whoami(name):
    address = CLIENTS[name]["address"]

    info_to_send = f"\n+------------------------+\n|        WHO AM I        |\n+:----------------------:+\n"
    info_to_send += f"| Name: {name}" + " "*(17-len(name)) + "|\n"
    info_to_send += f"| HOST: {address[0]}" + " "*8 + "|\n"
    info_to_send += f"| PORT: {address[1]}" + " "*(17-len(str(address[1]))) + "|\n"
    info_to_send += f"| TYPE: {CLIENTS[name]['type']}" + " "*(17-len(CLIENTS[name]["type"])) + "|\n"
    info_to_send += "+------------------------+"

    safe_send(SIMPLE_MESSAGE, info_to_send, name, SERVER)
    print(f"\r- [{NOW}] {name} ask the information about himself\n> ", end="")
                


def handle_list(name):
    list_to_send = f"\n+-------------------------+------------+\n|    CLIENTS CONNECTED    |    TYPE    |\n+:-----------------------:+:----------:+\n"
    
    with MYLOCK:
        for username in CLIENTS:
            to_add = "| " + username + " "*(24-len(username)) + f"| {CLIENTS[username]['type']}  |\n"
            if username == name:
                to_add = "| " + username + " (You)" + " "*(18-len(username)) + f"| {CLIENTS[username]['type']}  |\n"
            list_to_send += to_add
                    
    list_to_send += f"+-------------------------+------------+"

    safe_send(SIMPLE_MESSAGE, list_to_send, name, SERVER)
    print(f"\r- [{NOW}] {name} ask the list of connected clients\n> ", end="")


def analyze_message(message):
    """To decode the message"""

    split_message = message.split("|")

    return split_message


def enter_username():
    """To allow the user to input a correct username"""

    print("Enter your username")

    while True:
        name = input("--> ")

        if not name.strip():
            print("Name can't be empty")
            continue

        elif "|" in name:
            print("Name can't contains pype symbol '|'")

        elif " " in name:
            print("Username can't contain spaces, reenter it a new ")
            split_name = name.split()
            recommanded_name = "_".join(split_name)
            print(f"Recommendation: {recommanded_name}")

            continue

        elif len(name) <= 2:
            print("Name is too short")
            continue
        
        elif len(name) > 15:
            print("Name is too long")
            continue

        else:
            break

    return name


def enter_password():
    
    print("Enter your password")

    while True:
        password = input("--> ")

        if not password.strip():
            print("Password cannot be empty")
            continue
            
        elif "|" in password:
            print("Password can't contais pype symbol '|'")
            continue

        elif len(password) < 4:
            print("Password is too short")
            continue

        else:
            break
    
    return password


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
        print(f"The port {PORT} is already used by another program")
        sys.exit()

    Server = AdminCommand()
    Server.start()
    while True:
        try:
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
            sys.exit()
