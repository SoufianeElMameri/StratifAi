import json
import urllib.request
import urllib.error
from services.firebase_config import FIREBASE_API_KEY

# firebase url for signup
SIGNUP_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"

# firebase url for login
LOGIN_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"


# send post request to firebase
def send_auth_request(url, email, password):
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"}
    )

    try:
        response = urllib.request.urlopen(request)
        result = json.loads(response.read().decode("utf-8"))
        return True, "Success", result

    except urllib.error.HTTPError as error:
        error_data = json.loads(error.read().decode("utf-8"))
        message = error_data.get("error", {}).get("message", "Auth failed")
        return False, message, None


# create new user
def signup_user(email, password):
    return send_auth_request(SIGNUP_URL, email, password)


# login existing user
def login_user(email, password):
    return send_auth_request(LOGIN_URL, email, password)