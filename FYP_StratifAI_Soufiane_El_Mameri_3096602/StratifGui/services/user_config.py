current_user = None
id_token = None
refresh_token = None


# save current logged in user
def set_user(user_data):
    global current_user, id_token, refresh_token

    current_user = user_data
    id_token = user_data.get("idToken")
    refresh_token = user_data.get("refreshToken")


# get current user id
def get_user_id():
    if not current_user:
        return None

    return current_user.get("localId")


# get current id token
def get_id_token():
    return id_token


# clear current user
def clear_user():
    global current_user, id_token, refresh_token

    current_user = None
    id_token = None
    refresh_token = None