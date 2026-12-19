
import enum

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
