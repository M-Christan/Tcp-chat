
from src.common import MYLOCK, CLIENTS
from src.common import LOGOUT_RESPONSE_REQUEST, SERVER, NOW, SIMPLE_MESSAGE, REASON2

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

