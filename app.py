import os
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, make_response, Response
from sqlalchemy import create_engine, MetaData, select, insert, or_, update
from datetime import datetime

load_dotenv()

PSQL_USER = os.getenv("PSQL_USER")
PSQL_PASSWORD = os.getenv('PSQL_PASSWORD')
DB_ADDR = os.getenv("DB_ADDR")
DB_NAME = os.getenv("DB_NAME")
AUTH_ADDR = os.getenv("AUTH_ADDR")
AUTH_PORT = os.getenv("AUTH_PORT")
GROUP_ADDR = os.getenv("GROUP_ADDR")
GROUP_PORT = os.getenv("GROUP_PORT")
MESSAGE_ADDR = os.getenv("MESSAGE_ADDR")
MESSAGE_PORT = os.getenv("MESSAGE_PORT")

app = Flask(__name__)
# TODO: setup .env file when deploying
engine = create_engine("postgresql+psycopg2://" + PSQL_USER + ":" + PSQL_PASSWORD + "@" + DB_ADDR + "/" + DB_NAME)
metadata = MetaData()
metadata.reflect(bind=engine)

groups_table = metadata.tables["groups"]
users_table = metadata.tables["users"]
user_group_table = metadata.tables["user_group"]
messages_table = metadata.tables["message"]

@app.route("/")
def initial_page():
    return render_template("message_page.html")

@app.route("/messages/<int:group_id>")
def get_messages(group_id):
    res = requests.get(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/messages/{group_id}")
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

@app.route("/messages/recent/<int:group_id>")
def get_new_messages(group_id):
    user_id = 1 # Replace this by the real user_id in the session
    res = requests.get(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/messages/recent/{group_id}/{user_id}")
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

# Add timestamp
@app.route("/message", methods=["POST"])
def new_message():
    data = {"message": request.form["message"], "user_id": request.form["user_id"], "group_id": request.form["group_id"]}
    res = requests.post(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/message", data=data)
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

@app.route("/groups")
def search_groups():
    # TODO: Change this to use sessions
    user_id = 1
    params = {"group_search": request.args.get("group_search", ""), "active_group": request.args.get("active_group", "")}
    res = requests.get(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/groups/{user_id}", params=params)
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

@app.route("/new_chat_modal")
def get_new_chat_modal():
    # TODO: change user to current user when using sessions
    return render_template("partials/new_chat_modal.html", user=1)

@app.route("/chat", methods=["POST"])
def create_new_chat():
    # TODO: Change this to use sessions
    data = {"me": request.form["me"], "my_username": "alice", "user": request.form["user"]}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/chat", data=data)
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

@app.route("/new_group_modal")
def get_new_group_modal():
    return render_template("partials/new_group_modal.html", user=1)

@app.route("/user/modal", methods=["POST"])
def add_user_input():
    # TODO: Change this to use sessions
    data = {"user": request.form["user"], "group_users": request.form.getlist("group_users")}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/user/modal", data=data)
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])

@app.route("/group", methods=["POST"])
def create_group():
    data = {"group_name": request.form["group_name"], "group_users": request.form.getlist("group_users")}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/group", data=data)
    
    return Response(res.content, status=res.status_code, content_type=res.headers['Content-Type'])