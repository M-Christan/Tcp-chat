
import sys

from src.common import enter_username, enter_password
from src.common import SERVER, NOW, CONNECT_ACCOUNT, REGISTER, LOGIN
from .utils import send_request, receive_request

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

