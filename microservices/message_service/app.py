import os
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, make_response, jsonify, Response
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
GROUP_ADDR = os.getenv("GROUP_ADDR")
GROUP_PORT = os.getenv("GROUP_PORT")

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

messages_table = metadata.tables["message"]

# TODO: Check if it is ok to add redundancy in message schame (adding the username of the sender)
@app.route("/api/messages/<int:group_id>")
def get_messages(group_id):
    messages_data = []
    user_id = int(request.form["user_id"])

    with engine.begin() as conn:
        # Get all messages of group
        result = conn.execute(
            select(messages_table)
            .where(messages_table.c.group_id == group_id)
            .order_by(messages_table.c.time.desc())
        ).mappings().all()

        # Get ids of all senders
        user_ids = {msg["sender"] for msg in result}
        params = [("id", id) for id in user_ids]

        # Get username of each sender
        res = requests.get(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/username", params=params)

        # Returns a dictionary of user_id:username
        usernames = res.json()
        
        res = requests.put(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/last_seen/{group_id}/{user_id}")
        if not res.ok:
            print("Error while updating last_seen in get_messages")

    for row in result:
        message = dict(row)
        message["username"] = usernames[str(message["sender"])]
        print("DEBUG MESSAGE", message["sender"], user_id)
        print(type(message["sender"]), type(user_id))
        message["mine"] = message["sender"] == user_id
        message["time"] = message["time"].strftime("%H:%Mh")
        messages_data.append(message)
    
    return jsonify({"messages": messages_data, "group_id": group_id, "user_id": user_id})

@app.route("/api/messages/recent/<int:group_id>/<int:user_id>")
def get_new_messages(group_id, user_id):
    messages_data = []
    with engine.begin() as conn:
        # Get last_seen
        res = requests.get(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/last_seen/{group_id}/{user_id}",)
        if not res.ok:
            print("Error while updating last_seen in get_messages")

        last_seen = res.json()["last_seen"]
        
        # Get recent messages
        result = conn.execute(
            select(messages_table)
            .where(messages_table.c.group_id == group_id, res.json()["last_seen"] < messages_table.c.time )
            .order_by(messages_table.c.time.desc())
        ).mappings().all()

        # Get ids of all senders
        user_ids = {msg["sender"] for msg in result}
        params = [("id", user_id) for user_id in user_ids]

        # Get username of each sender
        res = requests.get(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/username", params=params)

        # Returns a dictionary of user_id:username
        usernames = res.json()

        # Update last seen
        res = requests.put(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/last_seen/{group_id}/{user_id}")
        if not res.ok:
            print("Error while updating last_seen in get_messages")

        for row in result:
            message = dict(row)
            message["username"] = usernames[str(message["sender"])]
            message["mine"] = message["sender"] == user_id
            print("LAST SEEN:", last_seen, "MSG TIME", message["time"])
            message["time"] = message["time"].strftime("%H:%Mh")
            messages_data.append(message)

    return jsonify({"messages": messages_data, "group_id": group_id})

@app.route("/api/message", methods=["POST"])
def new_message():
    with engine.begin() as conn:
        message, user_id, group_id = (request.form["message"], int(request.form["user_id"]), int(request.form["group_id"]))
        msg_time = datetime.now()
        conn.execute(
            insert(messages_table)
            .values(text=message, sender=user_id, group_id=group_id, time=msg_time)
        )

        res = requests.put(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/last_seen/{group_id}/{user_id}")
        if not res.ok:
            print("Error while updating last_seen in get_messages")

        message = {"text": message, "mine": True, "time": msg_time.strftime("%H:%Mh")}

    return jsonify({"messages": [message], "group_id": group_id, "user_id": user_id})

@app.route("/api/last_message/<int:group_id>")
def last_message(group_id):
    with engine.begin() as conn:
        msg = conn.execute(
                select(messages_table)
                .where(messages_table.c.group_id == group_id)
                .order_by(messages_table.c.time.desc())
                .limit(1)
            ).mappings().first()
    
    if msg is not None:
        return jsonify({"message": dict(msg)})
    else:
        return jsonify({"message": msg})
