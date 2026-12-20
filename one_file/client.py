
import socket
import threading
import enum
import time
import json
import sys
import os

class shutdown(enum.Enum):
    REASON1 = "DISCONNECT"
    REASON2 = "FORCE"
    REASON3 = "UNKNOWN"

REASON1 = shutdown.REASON1.value
REASON2 = shutdown.REASON2.value
REASON3 = shutdown.REASON3.value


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

STATE = False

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


with open("src/common/config.json", "r", encoding="utf8") as file:
    configuration = json.load(file)
BUFFERSIZE = configuration["BUFFERSIZE"]
HOST = configuration["HOST"]
PORT = configuration["PORT"]
ENCODAGE = configuration["ENCODAGE"]

NOW = time.strftime("%H:%M:%S")

SERVER = "SERVER"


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


def connect_on_account(mysocket):
    print("Enter your username")
    name = input("--> ")

    print("Enter your password")
    password = input("--> ")

    send_request(CONNECT_ACCOUNT, f"{name}|{password}", SERVER, mysocket)

    response_request = receive_request(mysocket)

    print(NOW, response_request[2])
    if not response_request[0]:
        mysocket.close()
        sys.exit()


def permanent_account(mysocket):
    name = enter_username()

    password = enter_password()

    send_request(REGISTER, f"{name}|{password}", SERVER, mysocket)

    response_request = receive_request(mysocket)

    print(NOW, response_request[2])


def temporary_account(mysocket):
    name = enter_username()

    send_request(LOGIN, name, SERVER, mysocket)

    response_request = receive_request(mysocket)

    print(NOW, response_request[2])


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


def start_thread(connection):
    """To start all the thread"""

    Thread_emission = Emission(connection)
    Thread_Reception = Reception(connection)
    Thread_emission.start()
    Thread_Reception.start()


def init_connection():

    try:
        mysocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        mysocket.connect((HOST, PORT))

        return mysocket
    
    except ConnectionRefusedError:
        print("Server is not yet started")
        sys.exit()


def main():
    """Main function"""

    os.system("cls" if os.name == "nt" else "clear")
    print("Choose on of these following options")
    print("1) Connect in an exist account")
    print("2) Create an account")

    while True:
        try:
            choice1 = int(input("[1/2]--> "))

            possible_entry = [1, 2]
            if choice1 not in possible_entry:
                print("Entry out of range")
                continue

            if len(str(choice1)) > 1:
                print("Enter only one digits")
                continue

            break
        except ValueError:
            print("wrong entry")

    if choice1 == 2:
        print("what kind of account would you want to create")
        print("1) Permanent account")
        print("2) Temporary account (Only for this session)")

        while True:
            try:
                choice2 = int(input("[1/2]--> "))
                possible_entry = [1, 2]
                if choice2 not in possible_entry:
                    print("Entry out of range")
                    continue
                if len(str(choice2)) > 1:
                    print("Enter only one digits")
                    continue
            
                break
            except ValueError:
                print("wrong entry")

        if choice2 == 1:
            mysocket = init_connection()
            permanent_account(mysocket)
            start_thread(mysocket)
        
        elif choice2 == 2:
            mysocket = init_connection()
            temporary_account(mysocket)
            start_thread(mysocket)

    elif choice1 == 1:
        mysocket = init_connection()
        connect_on_account(mysocket)
        start_thread(mysocket)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        sys.exit()

    except Exception as e:
        print(f"An error occured: {e}")
