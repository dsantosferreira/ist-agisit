import os
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, make_response
from sqlalchemy import create_engine, MetaData, select, insert, or_, update
from datetime import datetime

load_dotenv()

PSQL_USER = os.getenv("PSQL_USER")
PSQL_PASSWORD = os.getenv('PSQL_PASSWORD')
DB_ADDR = os.getenv("DB_ADDR")
DB_NAME = os.getenv("DB_NAME")
GROUP_ADDR = os.getenv("GROUP_ADDR")
GROUP_PORT = os.getenv("GROUP_PORT")
MESSAGE_ADDR = os.getenv("MESSAGE_ADDR")
MESSAGE_PORT = os.getenv("MESSAGE_PORT")

app = Flask(__name__)
# TODO: setup .env file when deploying
engine = create_engine("postgresql+psycopg2://" + PSQL_USER + ":" + PSQL_PASSWORD + "@" + DB_ADDR + "/" + DB_NAME)
metadata = MetaData()
metadata.reflect(bind=engine)

users_table = metadata.tables["users"]

@app.route("/api/username")
def get_usernames():
    user_ids = request.args.getlist("id")
    res = {}

    with engine.connect() as conn:
        for user_id in user_ids:
            result = conn.execute(
                select(users_table.c.username)
                .where(users_table.c.id == user_id)
            ).mappings().fetchone()
            res[user_id] = result["username"]
    
    return res, 200

@app.route("/api/user")
def get_user():
    user_id = request.args.get("id")

    with engine.connect() as conn:
        result = conn.execute(
            select(users_table).where(users_table.c.username == user_id)
        ).mappings().first()
    
    return jsonify({"user": dict(result)})
