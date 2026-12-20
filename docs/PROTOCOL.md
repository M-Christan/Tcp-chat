
# TCP Chat Protocol

`Version 1.0`

This document will explains the way of connection and the format used by the client to connect with the server.

All data are encoded in `UTF-8`

Each packet is composed of three fields separed by the separator `|`

## Protocol Overview

Transport protocol: TCP

Encoding: UTF-8

Separator: `|`

---

## General Format

From client, general structure of the message is

```text
TYPE|TARGET|DATA
```

From server

```text
TYPE|SENDER|DATA
```

- TYPE: It's the type of the request or the response

- TARGET: It's the destinator of the message or the request. Target can be:
   - `SERVER`: for a request to the server
   - `*`: for a message to send to the every client
   - Client name: to send a private message to a client

- SENDER: It's the sender of the message

- DATA: It's content of the request

---

## Different Type of Packet

### Login

Ask the connection to the server

```text
SYN|SERVER|username
```

username is the name of the client

Response can be:

```text
ACK|SERVER|Connection accepted
```

If the connetion is was unfolded normally.

Or

```text
ERR|SERVER|Name username already used, changed by new_username
```

If the username is already taken by a client or already present into the database.

### Register

To register a permanent account into database.

```text
REGISTER|SERVER|username|password
```

Response can be:

```text
ACK|SERVER|Account registered successfully
```

If everything is good.

Or

```text
ERR|SERVER|Name username already used, changed by new_username
```

If the username is already taken by a client or already present into the database.

### Connect in an account

To connect in an account already registered into the database

```text
CONNECT|SERVER|username|password
```

Response can be:

```text
ACK|SERVER|Connection accepted
```

If the account exists and free to use.

Or

```text
FAIL|SERVER|Invalid credentials
```

If the account doesn't exists or the username or password is/are invalid.

Or

```text
FAIL|SERVER|Someone already connected to the account
```

If the account exists and the username and password match with those in the database but a client is already connected in the account.

### Message 

The structure of the message in the connection:

```text
MESSAGE|*|message_content
```

It send a `message` for every client `*`.

### Private

To send a private message to a specific client

```text
PRIVATE|target_client|message
```

It send the `message` to the `target_client`

Response can be:

```text
MESSAGE|SERVER|Message sent successfully
```

If the message was sent to the `target_client`

Or

```text
MESSAGE|SERVER|Client not found or disconnected
```

If the client doesn't exist.

### List

To get the list of the connected client

```text
LIST|SERVER|Clients connected
```

Response can be

```text
MESSAGE|SERVER|LIST-CLIENTS
```

Where `LIST-CLIENTS` is an array of the connected clients

### Whoami

To get the information about the user

```text
WHOAMI|SERVER|Information of connection
```

Response can be:

```text
MESSAGE|SERVER|INFO-CLIENT
```

Where `INFO-CLIENT` is an array of the information about the client.

### Help

To get the list of the help command

```text
HELP|SERVER|Help command
```

Server gives the help command in the packet

```text
MESSAGE|SERVER|HELP-COMMAND
```

Where `HELP-COMMAND` is an array of the list of available command and his description.

### Logout

To logout, the client send

```text
FIN|SERVER|Disconnect
```

Server sends

```text
ACK-FIN|SERVER|DISCONNECT
```

After that, the client can end the connection, and the server delete the client from the list of connected client.

Therefore, client can be forced to disconnect by the server using the Administrator command

---

## Diagramm

```text

CLIENT: Carlo                          SERVER                          CLIENT: Bob

                                 Login to the server
SYN|SERVER|Carlo ----------------------->
      <------------------ ACK|SERVER|Connection accepted

                                         <------------------------- SYN|SERVER|ALICE
                          ACK|SERVER|Connection accepted ------------------->


                                Send a simple message

MESSAGE|*|Hello world ------------------>
                              MESSAGE|Carlo|Hello world -------------------->


                              Send a private message

PRIVATE|Bob|Hi guy --------------------->
                              PRIVATE|Carlo|Hi guy ------------------------->


                               Logout the connection

FIN|SERVER|Disconnect ------------------>
      <-------------------- ACK-FIN|SERVER|DISCONNECT

                           Carlo's connection closed

                   MESSAGE|SERVER|Client Carlo disconnected ---------------->

```
