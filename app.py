import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, make_response
from sqlalchemy import create_engine, MetaData, select, insert, or_, update
from datetime import datetime

load_dotenv()

PSQL_USER = os.getenv("PSQL_USER")
PSQL_PASSWORD = os.getenv('PSQL_PASSWORD')
DB_ADDR = os.getenv("DB_ADDR")
DB_NAME = os.getenv("DB_NAME")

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
    with engine.connect() as conn:
        user_id = 1 # Replace this by the real user_id in the session
        groups = conn.execute(
            select(groups_table.c.id, groups_table.c.name, user_group_table.c.private_chat_username)
            .join(user_group_table, groups_table.c.id == user_group_table.c.group_id)
            .where(user_group_table.c.user_id == user_id)
        ).mappings().all()

        return render_template("message_page.html", groups=groups)

@app.route("/messages/<int:group_id>")
def get_messages(group_id):
    messages_data = []
    user_id = 1 # Replace this by the real user_id in the session
    with engine.begin() as conn:
        result = conn.execute(
            select(messages_table, users_table.c.username)
            .join(users_table, messages_table.c.sender == users_table.c.id)
            .where(messages_table.c.group_id == group_id)
            .order_by(messages_table.c.time.desc())
        ).mappings().all()

        conn.execute(
            update(user_group_table)
            .where(user_group_table.c.user_id == user_id, user_group_table.c.group_id == group_id)
            .values(last_seen=datetime.now())
        )
    
    for row in result:
        message = dict(row)
        message["mine"] = message["sender"] == user_id
        message["time"] = message["time"].strftime("%H:%Mh")
        messages_data.append(message)
    
    return render_template("partials/message_area.html", messages=messages_data, group_id=group_id, user_id=user_id)

@app.route("/messages/<int:group_id>/recent")
def get_new_messages(group_id):
    messages_data = []
    user_id = 1 # Replace this by the real user_id in the session
    with engine.begin() as conn:
        result = conn.execute(
            select(user_group_table.c.last_seen)
            .where(user_group_table.c.group_id == group_id, user_group_table.c.user_id == user_id)
        ).mappings().first()

        result = conn.execute(
            select(messages_table)
            .where(messages_table.c.group_id == group_id, result["last_seen"] < messages_table.c.time )
            .order_by(messages_table.c.time.desc())
        ).mappings().all()

        conn.execute(
            update(user_group_table)
            .where(user_group_table.c.user_id == user_id, user_group_table.c.group_id == group_id)
            .values(last_seen=datetime.now())
        )

        for row in result:
            message = dict(row)
            message["mine"] = message["sender"] == user_id
            messages_data.append(message)

    return render_template("partials/messages.html", messages=messages_data, group_id=group_id)

# Add timestamp
@app.route("/message", methods=["POST"])
def new_message():
    with engine.begin() as conn:
        message, user_id, group_id = (request.form["message"], int(request.form["user_id"]), int(request.form["group_id"]))
        msg_time = datetime.now()
        conn.execute(
            insert(messages_table)
            .values(text=message, sender=user_id, group_id=group_id, time=msg_time)
        )

        conn.execute(
            update(user_group_table)
            .where(user_group_table.c.user_id == user_id, user_group_table.c.group_id == group_id)
            .values(last_seen=msg_time)
        )

        message = {"text": message, "mine": True, "time": msg_time.strftime("%H:%Mh")}
    return render_template("partials/new_message.html", messages=[message], group_id=group_id, user_id=user_id)

@app.route("/group")
def search_groups():
    query = request.args.get("group_search", "")
    active_group = request.args.get("active_group", "")

    # TODO: Change this to use sessions
    user_id = 1

    with engine.begin() as conn:
        # Get all groups
        groups = []
        results = conn.execute(
            select(groups_table.c.id, groups_table.c.name, groups_table.c.create_time, user_group_table.c.private_chat_username)
            .join(user_group_table, groups_table.c.id == user_group_table.c.group_id)
            .where(user_group_table.c.user_id == user_id, or_(groups_table.c.name.ilike(f"%{query}%"), user_group_table.c.private_chat_username.ilike(f"%{query}%")))
        ).mappings().all()

        # Fetch the last message from each group
        for group in results:
            group = dict(group)
            msg = conn.execute(
                select(messages_table)
                .where(messages_table.c.group_id == group["id"])
                .order_by(messages_table.c.time.desc())
                .limit(1)
            ).mappings().first()

            group["active"] = active_group != "" and group["id"] == int(active_group)
            
            if msg:
                msg = dict(msg)
                sender_id = msg["sender"]
                msg["sender"] = conn.execute(
                    select(users_table.c.username)
                    .where(users_table.c.id == msg["sender"])
                ).mappings().first()["username"]

        # Check if user has seen the message
                result = conn.execute(
                    select(user_group_table.c.last_seen)
                    .where(user_group_table.c.group_id==group["id"], user_group_table.c.user_id==user_id)
                ).mappings().first()

                msg["unseen"] = result["last_seen"] < msg["time"] and msg["sender"] != sender_id
                group["time"] = msg["time"]
                group["msg"] = msg
                msg["time"] = msg["time"].strftime("%H:%Mh")

            else:
                group["time"] = group["create_time"]
            groups.append(group)

        # Order the groups according to the date of the last message or date of group creation
        groups = sorted(groups, key=lambda g: g["time"], reverse=True)
        

    return render_template("partials/group_list.html", groups=groups)

@app.route("/new_chat_modal")
def get_new_chat_modal():
    # TODO: change user to current user when using sessions
    return render_template("partials/new_chat_modal.html", user=1)

@app.route("/chat", methods=["POST"])
def create_new_chat():
    me = request.form["me"]
    my_username = "alice1"
    user = request.form["user"]
    with engine.begin() as conn:
        # Verify the user exists
        result = conn.execute(
            select(users_table).where(users_table.c.username == user)
        ).mappings().first()

        if result is None:
            return make_response(render_template("partials/new_chat_form.html", submit_error="User with username " + user + " does not exist"), 422)
        user_id = result["id"]

        # Verify there isn't a private chat with user already
        ug1 = user_group_table.alias("ug1")
        ug2 = user_group_table.alias("ug2")

        stmt = (
            select(ug1.c.group_id)
            .select_from(
                ug1.join(ug2, ug1.c.group_id == ug2.c.group_id)
            )
            .where(
                ug1.c.user_id == me,
                ug2.c.user_id == user_id,
                ug1.c.private_chat_user == user_id,
                ug2.c.private_chat_user == me
            )
            .limit(1)
        )

        result = conn.execute(stmt).first()

        if result:
            return make_response(render_template("partials/new_chat_form.html", submit_error="You already have a private chat with " + user), 422)
        
        # Create chat
        group_create_date = datetime.now()
        result = conn.execute(
            insert(groups_table).values(create_time=group_create_date).returning(groups_table)
        ).mappings().fetchone()

        conn.execute(
            insert(user_group_table).values(group_id=result["id"], user_id=me, private_chat_user=user_id, private_chat_username=user, last_seen=group_create_date)
        )

        conn.execute(
            insert(user_group_table).values(group_id=result["id"], user_id=user_id, private_chat_user=me, private_chat_username=my_username, last_seen=group_create_date)
        )

        return render_template("partials/group_entry.html", swap=True, group={"id": result['id'], "private_chat_username": user})

@app.route("/new_group_modal")
def get_new_group_modal():
    return render_template("partials/new_group_modal.html", user=1)

@app.route("/user/modal", methods=["POST"])
def add_user_input():
    user = request.form["user"]
    with engine.begin() as conn:
        # Verify the user exists
        result = conn.execute(
            select(users_table).where(users_table.c.username == user)
        ).mappings().first()

        if result is None:
            return render_template("partials/add_user_to_group.html", error="User with username " + user + " does not exist")
        user_id = result["id"]

        # Verify user hasn't been added to the group already
        users = request.form.getlist("group_users")
        if str(user_id) in users:
            return render_template("partials/add_user_to_group.html", error="User with username " + user + " has already been added to the group")

        return render_template("partials/add_user_to_group.html", success="User " + user + " has been added to the group", new_user={"id": user_id, "username": user})

@app.route("/group", methods=["POST"])
def create_group():
    group_name = request.form["group_name"]
    users = request.form.getlist("group_users")

    if len(users) < 2:
        return make_response(render_template("partials/new_group_form.html", submit_error="Group has to have at least 2 members"), 422)

    with engine.begin() as conn:
        group_create_time = datetime.now()
        result = conn.execute(
            insert(groups_table).values(name=group_name, create_time=group_create_time).returning(groups_table)
        ).mappings().fetchone()

        for user in users:
            conn.execute(
                insert(user_group_table).values(group_id=result["id"], user_id=user, last_seen=group_create_time)
            )
        
        return render_template("partials/group_entry.html", swap=True, group={"name": group_name, "id": result['id'], "private_chat_username": None})