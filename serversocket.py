import socket
import threading
import dbhelpers
import datetime
from protocol import protocol as mp
import errors
import json
import sys

HOST = "127.0.0.1"
PORT = "8500"

if sys.argv[1] == "prod":
    HOST = "62.60.178.229"

def send_history(socket_client, sender_username):
    all_chats = dbhelpers.get_all_chats(sender_username=sender_username)
    mp.send_jason(socket_client, all_chats)


def save_message_to_history(received, sender_username, receiver_username):
    time = str(datetime.datetime.now().time())
    date = str(datetime.date.today())
    message_id = dbhelpers.save_message(received, date, time)
    sender_id = dbhelpers.get_id_by_username(sender_username)
    receiver_id = dbhelpers.get_id_by_username(receiver_username)
    dbhelpers.save_messaging_history(sender_id, receiver_id, message_id)


def get_message(socket_client):
    sender_username = check_client(socket_client)
    if sender_username is None:
        return None
    send_history(socket_client, sender_username)
    message_ids = mp.recv_information(socket_client)[1]
    message_ids = json.loads(message_ids)
    for a in message_ids:
        dbhelpers.update_database("messages", "is_read", True, "id", "=", a)
    while True:
        received = mp.recv_information(socket_client)
        if received[0] == "JSN":
            received2 = json.loads(received[1])
        if received2["message"] == "" or received2["message"] == "exit":
            mp.send_text(socket_client, "Ok Exit")
            del all_clients[sender_username]
            break
        if received2["receiver_username"] in all_clients:
            receiver_client = all_clients[f"{received2["receiver_username"]}"]
            dicti = {"message": received2["message"], "sender_username": sender_username}
            mp.send_jason(receiver_client, dicti)
        save_message_to_history(received2["message"], sender_username, received2["receiver_username"])


def check_client(socket_client):
    for a in range(1, 4):
        username = mp.recv_information(socket_client)[1]
        password = mp.recv_information(socket_client)[1]
        if dbhelpers.authenticate(username, password):
            mp.send_text(socket_client, "1")
            all_clients[username] = socket_client
            return username
        else:
            mp.send_text(socket_client, "0")

socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket.bind((HOST, PORT))
socket.listen()


all_clients = {}


while True:
    connection_list = socket.accept()
    socket_client = connection_list[0]
    address = connection_list[1]
    print(f"connected by {address}")
    thread = threading.Thread(target=get_message, args=[socket_client])
    thread.start()

socket.close()
