import os
import requests
from dotenv import load_dotenv
from flask import Flask, request, Response, jsonify, Response
from sqlalchemy import create_engine, MetaData, select, insert, or_, update
from datetime import datetime
from prometheus_flask_exporter import PrometheusMetrics
from prometheus_client import Gauge, CollectorRegistry, multiprocess, generate_latest, CONTENT_TYPE_LATEST, REGISTRY

load_dotenv()

PSQL_USER = os.getenv("PSQL_USER")
PSQL_PASSWORD = os.getenv('PSQL_PASSWORD')
DB_ADDR = os.getenv("DB_ADDR")
DB_NAME = os.getenv("DB_NAME")
AUTH_ADDR = os.getenv("AUTH_ADDR")
AUTH_PORT = os.getenv("AUTH_PORT")
MESSAGE_ADDR = os.getenv("MESSAGE_ADDR")
MESSAGE_PORT = os.getenv("MESSAGE_PORT")

app = Flask(__name__)
metrics = PrometheusMetrics.for_app_factory()
metrics.init_app(app)

@app.route("/metrics")
def metrics_endpoint():
    registry = CollectorRegistry()
    multiprocess.MultiProcessCollector(registry)
    data = generate_latest(registry)
    return Response(data, mimetype=CONTENT_TYPE_LATEST)

@app.route("/process-metrics")
def process_metrics():
    data = generate_latest(REGISTRY)
    return Response(data, mimetype=CONTENT_TYPE_LATEST)
engine = create_engine("postgresql+psycopg2://" + PSQL_USER + ":" + PSQL_PASSWORD + "@" + DB_ADDR + "/" + DB_NAME)
metadata = MetaData()
metadata.reflect(bind=engine)

groups_table = metadata.tables["groups"]
user_group_table = metadata.tables["user_group"]

@app.route("/api/last_seen/<int:group_id>/<int:user_id>", methods=["GET"])
def get_last_seen(group_id, user_id):
    with engine.connect() as conn:
        result = conn.execute(
            select(user_group_table.c.last_seen)
            .where(user_group_table.c.user_id == user_id, user_group_table.c.group_id == group_id)
        ).mappings().fetchone()
    
    last_seen_str = result["last_seen"].strftime("%Y-%m-%d %H:%M:%S.%f")
    return jsonify({"last_seen": last_seen_str})

@app.route("/api/last_seen/<int:group_id>/<int:user_id>", methods=["PUT"])
def update_last_seen(group_id, user_id):
    with engine.begin() as conn:
        conn.execute(
            update(user_group_table)
            .where(user_group_table.c.user_id == user_id, user_group_table.c.group_id == group_id)
            .values(last_seen=datetime.now())
        )
    
    return Response(status=200)

@app.route("/api/groups/<int:user_id>")
def search_groups(user_id):
    query = request.args.get("group_search", "")
    active_group = request.args.get("active_group", "")

    with engine.begin() as conn:
        # Get all groups
        groups = []
        results = conn.execute(
            select(groups_table.c.id, groups_table.c.name, groups_table.c.create_time, user_group_table.c.private_chat_username)
            .join(user_group_table, groups_table.c.id == user_group_table.c.group_id)
            .where(user_group_table.c.user_id == user_id, or_(groups_table.c.name.ilike(f"%{query}%"), user_group_table.c.private_chat_username.ilike(f"%{query}%")))
        ).mappings().all()

        # Fetch the last message from each group
        # TODO: Instead of doing this, single request to get the messages and single request to get the usernames
        for group in results:
            group = dict(group)
            res = requests.get(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/last_message/{group['id']}")
            if not res.ok:
                print("Error while fetching most recent message from group")
            msg = res.json()["message"]

            group["active"] = active_group != "" and group["id"] == int(active_group)
            
            if msg:
                msg = dict(msg)
                sender_id = msg["sender"]

                params = [("id", sender_id)]
                res = requests.get(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/username", params=params)
                msg["sender"] = res.json()[str(sender_id)]

                result = conn.execute(
                    select(user_group_table.c.last_seen)
                    .where(user_group_table.c.group_id==group["id"], user_group_table.c.user_id==user_id)
                ).mappings().first()

                msg["time"] = datetime.strptime(msg["time"], "%a, %d %b %Y %H:%M:%S %Z")

                msg["unseen"] = result["last_seen"] < msg["time"] and msg["sender"] != sender_id
                group["time"] = msg["time"]
                group["msg"] = msg
                msg["time"] = msg["time"].strftime("%H:%Mh")

            else:
                group["time"] = group["create_time"]
            groups.append(group)

        # Order the groups according to the date of the last message or date of group creation
        groups = sorted(groups, key=lambda g: g["time"], reverse=True)
        
    for group in groups:
        group["time"] = group["time"].strftime("%H:%Mh")
    return jsonify({"groups": groups})

@app.route("/api/chat", methods=["POST"])
def create_new_chat():
    me = request.form["me"]
    my_username = request.form["my_username"]
    user = request.form["user"]

    with engine.begin() as conn:
        # Verify the user exists
        params = [("id", user)]
        res = requests.get(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/user", params=params)
        result = res.json()["user"]

        if result is None:
            return jsonify({"error": "User with username " + user + " does not exist"}), 422
        user_id = result["id"]

        if int(me) == user_id:
            return jsonify({"error": "You cannot start a chat with yourself"}), 422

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
            return jsonify({"error": "You already have a private chat with " + user}), 422
        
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

        result = dict(result)
        result["time"] = result["create_time"].strftime("%H:%Mh")

        return jsonify({"swap": True, "group": {"id": result['id'], "private_chat_username": user, "time": result["time"]}}), 200

@app.route("/api/user/modal", methods=["POST"])
def add_user_input():
    user = request.form["user"]
    with engine.begin() as conn:
        # Verify the user exists
        params = [("id", user)]
        res = requests.get(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/user", params=params)
        result = res.json()["user"]

        if result is None:
            return jsonify({"error": "User with username " + user + " does not exist"}), 404
        user_id = result["id"]

        # Verify user hasn't been added to the group already
        users = request.form.getlist("group_users")
        if str(user_id) in users:
            return jsonify({"error": "User with username " + user + " has already been added to the group"}), 422

        return jsonify({"success": "User " + user + " has been added to the group", "new_user": {"id": user_id, "username": user}}), 200

@app.route("/api/group", methods=["POST"])
def create_group():
    group_name = request.form["group_name"]
    group_users = request.form.getlist("group_users")

    if len(group_users) < 2:
        return jsonify({"submit_error": "Group has to have at least 2 members"}), 422

    with engine.begin() as conn:
        group_create_time = datetime.now()
        result = conn.execute(
            insert(groups_table).values(name=group_name, create_time=group_create_time).returning(groups_table)
        ).mappings().fetchone()

        for user in group_users:
            conn.execute(
                insert(user_group_table).values(group_id=result["id"], user_id=user, last_seen=group_create_time)
            )
        
        result = dict(result)
        result["time"] = result["create_time"].strftime("%H:%Mh")
        
        return jsonify({"swap": True, "group": {"name": group_name, "id": result["id"], "private_chat_username": None, "time": result["time"]}})
