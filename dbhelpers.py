import json
import errors


def get_user_info_by_id(id: str) -> list[str, str]:
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    users_list = database_dict["users"]
    for user in users_list:
        if user["id"] == id:
            found_user = [user["username"], user["password"]]
            return found_user
    raise errors.UserNotFoundError(f"User id: {id} Not Found")


def get_id_by_username(username: str) -> str:
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    users_list = database_dict["users"]
    for user in users_list:
        if user["username"] == username:
            return user["id"]
    raise errors.UserNotFoundError(f"User {username} Not Found")


def authenticate(username, password):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    users_list = database_dict["users"]
    for user in users_list:
        if username == user["username"] and password == user["password"]:
            return True
    return False


def get_usernames(username):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    users_list = database_dict["users"]
    usernames = []
    for user in users_list:
        if user["username"] != username:
            usernames.append(user["username"])
    return usernames


def save_message(message, date, time):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    messages_list = database_dict["messages"]
    if messages_list == []:
        id = "1"
    else:
        id = str(int(messages_list[-1]["id"])+1)
    dict = {"id": id, "message": message, "date": date, "time": time, "is_read": False}
    messages_list.append(dict)
    file.close()
    file = open("data/database.json", "w", encoding="utf-8")
    json.dump(database_dict, file, ensure_ascii=False, indent=4)
    file.close()
    return id


def save_messaging_history(sender_id, receiver_id, message_id):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    history_list = database_dict["messaging_history"]
    if history_list == []:
        id = "1"
    else:
        id = str(int(history_list[-1]["id"]) + 1)
    dict = {"id": id, "sender_id": sender_id, "receiver_id": receiver_id, "message_id": message_id}
    history_list.append(dict)
    file.close()
    file = open("data/database.json", "w", encoding="utf-8")
    json.dump(database_dict, file, ensure_ascii=False, indent=4)
    file.close()
    return id


def get_messaging_history(sender_id, receiver_id):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    messages = database_dict["messages"]
    users = database_dict["users"]
    history = database_dict["messaging_history"]
    chat = []
    for message_h in history:
        if message_h["receiver_id"] == receiver_id and message_h["sender_id"] == sender_id:
            message_id = message_h["message_id"]
            message = get_message_by_id(message_id)
            text = message["message"]
            date = message["date"]
            is_sent = True
            is_read = message["is_read"]
            message_dict = {"message": text, "date": date, "is_sent": is_sent, "message_id": message_id, "is_read": is_read}
            chat.append(message_dict)
        elif message_h["receiver_id"] == sender_id and message_h["sender_id"] == receiver_id:
            message_id = message_h["message_id"]
            message = get_message_by_id(message_id)
            text = message["message"]
            date = message["date"]
            is_sent = False
            is_read = message["is_read"]
            message_dict = {"message": text, "date": date, "is_sent": is_sent, "message_id": message_id, "is_read": is_read}
            chat.append(message_dict)
    return chat


def get_message_by_id(id):
    file = open("data/database.json", "r", encoding="utf-8")
    database_dict = json.load(file)
    messages = database_dict["messages"]
    for message in messages:
        if id == message["id"]:
            return message
    raise errors.MessageNotFoundError(f"Message id: {id} Not Found")


def get_all_chats(sender_username):
    usernames = get_usernames(sender_username)
    all_chats = {}
    for receiver_username in usernames:
        all_chats[receiver_username] = get_messaging_history(get_id_by_username(sender_username), get_id_by_username(receiver_username))
    return all_chats

def update_database(table_name, field, value, condition_field, operator, condition_value):
    file = open("data/database.json", "r")
    database = json.load(file)
    for a in database[table_name]:
        if operator == "=" and a[condition_field] == condition_value or operator == "<" and a[condition_field] < condition_value or operator == ">" and a[condition_value] > condition_field:
            a[field] = value

    file.close()
    file = open("data/database.json", "w")
    json.dump(database, file, indent=4, ensure_ascii=False)
    file.close()
