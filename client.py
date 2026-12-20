
import socket
import sys
import os

from src.client import Emission, Reception, connect_on_account, permanent_account, temporary_account
from src.common import HOST, PORT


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

