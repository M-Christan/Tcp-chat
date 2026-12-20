
# TCP-CHAT

This project allows multiple clients to communicate though a TCP server. It was designed for educational purposes and to practice networking and concepts.

---

## Features

### Server

- Allows multiple client connections

- Monitors all connected clients

- Provides Administrator commands to manage the connected clients

### Clients

- Send message to connected clients

- Special commands are included for more information

- Send a private message to a client

- Receive notifications when clients connect or disconnect

---

## Special commands

### Server

| Command | Description |
|:-------:|:-----------:|
| LIST | Get a list of connected clients |
| HELP | Display the complete list of commands |
| CLEAR | Clear the terminal screen |
| CREATE | To create an account into database |
| INFO <client> | Get information about <client> |
| SEND <client> | To send a message to <client> |
| END SERVER | To exit the server |
| END <client> | To end the connection of <client> |

### Clients

| Command | Description |
|:-------:|:-----------:|
| \LIST | Get a list of connected clients |
| \WHOAMI | Get information about user |
| \HELP | Display the complete list of commands |
| \CLEAR | To clear the terminal |
| \END | Disconnect from the server |
| \PRIVATE <client> | Send private message to <client> |

---

## How It Works

The `client` will ask you the way of connection before connecting to the `server`. Once connected, the client will receive a message from the server about the connection.

Connected clients can exchange messages with other clients connected to the same server.

Clients receive notifications whenever another client joins or leaves the server.
---

## Project Structure

```text
tcp-chat/
|
|--- server.py
|--- client.py
|--- LICENSE
|--- README.md
|
|--- one_file/
|    |--- client.py
|    |--- server.py
|    |--- README.md
|
|--- Screenshot/
|    |--- server/
|    |    |--- Screenshot-1.png
|    |    |--- Screenshot-2.png
|    |    |--- Screenshot-3.png
|    |
|    |--- client/
|         |--- Screenshot-1.png
|         |--- Screenshot-2.png
|         |--- Screenshot-3.png
|         |--- Screenshot-4.png
|         |--- Screenshot-5.png
|         |--- Screenshot-6.png
|
|--- src/
|    |--- client/
|    |    |--- __init__.py
|    |    |--- class_thread.py
|    |    |--- connection.py
|    |    |--- utils.py
|    |
|    |--- server/
|    |    |--- __init__.py
|    |    |--- Admin_command.py
|    |    |--- database_management.py
|    |    |--- manage_client.py
|    |    |--- receive_clients.py
|    |    |--- utils.py
|    |
|    |--- common/
|         |--- __init__.py
|         |--- constants.py
|         |--- request.py
|         |--- utils.py
|         |--- config.json
|
|--- database/
|    |--- database.db
|
|--- docs/
     |--- PROTOCOL.md
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/M-Christan/tcp-chat.git
```

Move into the directory

```bash
cd tcp-chat
```

Run the server

```bash
python server.py
```

Run the client in on another computer or in the same computer if it's a local connection.

```bash
python client.py
```

No additional packages are required.

Please Change the `HOST` and `PORT` constants in the file `tcp-chat/common/config.json` if you want to connect on another IP address or an other port.

Sometimes the program tell that the port you want to use is already used by another program or a copy of this program is already started or not stopped correctly, to resolve this problem and run the program correctly, change port constant in an other and a right value in the file `tcp-chat/common/config.json`.

---

## Technologies

- Python
- Socket
- Threading
- SQLite3
- Hashlib

---

## Limitations

- Message longer than the buffer size may be received in multiple parts. Increase the `BUFFERSIZE` value in `tcp-chat/common/config.json` if you need to send larger messages.

- Clients and server must be connected to the same local network.

---

## License

This project is under the MIT License.

Feel free to use, modify and redistribute the project under the terms of the MIT License.

See the `LICENSE` file for more information.
