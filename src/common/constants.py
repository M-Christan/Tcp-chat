
import time
import json
import threading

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
