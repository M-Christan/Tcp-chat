
import hashlib
import sqlite3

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
