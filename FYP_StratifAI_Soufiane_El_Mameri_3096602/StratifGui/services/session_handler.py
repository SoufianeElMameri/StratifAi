import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SESSION_FILE = BASE_DIR / "services" / "session" / "session.json"

# function to save the login session
def save_session(user_data):
    session_data = {
        "email": user_data.get("email"),
        "localId": user_data.get("localId"),
        "refreshToken": user_data.get("refreshToken")
    }

    with open(SESSION_FILE, "w") as file:
        json.dump(session_data, file)


# function to load the saved session
def load_session():
    if not os.path.exists(SESSION_FILE):
        return None

    with open(SESSION_FILE, "r") as file:
        return json.load(file)


# function to delete the saved session
def clear_session():
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)


