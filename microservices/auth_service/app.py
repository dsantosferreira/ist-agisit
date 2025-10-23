import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request, Response
from sqlalchemy import create_engine, MetaData, select
from sqlalchemy.exc import IntegrityError
import secrets
from prometheus_flask_exporter import PrometheusMetrics
from prometheus_client import Gauge, CollectorRegistry, multiprocess, generate_latest, CONTENT_TYPE_LATEST, REGISTRY

from models import db, User

load_dotenv()

PSQL_USER = os.getenv("PSQL_USER")
PSQL_PASSWORD = os.getenv('PSQL_PASSWORD')
DB_ADDR = os.getenv("DB_ADDR")
DB_NAME = os.getenv("DB_NAME")
GROUP_ADDR = os.getenv("GROUP_ADDR")
GROUP_PORT = os.getenv("GROUP_PORT")
MESSAGE_ADDR = os.getenv("MESSAGE_ADDR")
MESSAGE_PORT = os.getenv("MESSAGE_PORT")

# API Init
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

users_table = metadata.tables["users"]

# Auth init
# TODO: Idk what to do with this - CHANGE?
app.config['SECRET_KEY'] = secrets.token_hex(24)
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql://" + PSQL_USER + ":" + PSQL_PASSWORD + "@" + DB_ADDR + "/" + DB_NAME
db.init_app(app)


# Auxiliary checks
MIN_USERNAME_LENGTH = 3
MAX_USERNAME_LENGTH = 20

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 20


def checkValidUsername(username):
    if not username:
        return 'Username is required.'
    if len(username) > MAX_USERNAME_LENGTH:
        return "Username must not be longer than 20 characters."
    if len(username) < MIN_USERNAME_LENGTH:
        return "Username must be at least 3 characters long."

    return None

def checkValidPassword(password):
    if not password:
        return 'Password is required.'
    if len(password) > MAX_PASSWORD_LENGTH:
        return "Password must not be longer than 20 characters."
    if len(password) < MIN_PASSWORD_LENGTH:
        return "Password must be at least 8 characters long."

    return None


# API

# Returns all usernames of the ids that are given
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
    
    return res

# Returns the user corresponding to the given id
@app.route("/api/user")
def get_user():
    user_id = request.args.get("id")

    with engine.connect() as conn:
        result = conn.execute(
            select(users_table).where(users_table.c.username == user_id)
        ).mappings().first()
    
    if result:
        return jsonify({"user": dict(result)})
    else:
        return jsonify({"user": None})


# Register/Login/Logout
@app.route('/api/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']
    error = None

    error = checkValidUsername(username) or checkValidPassword(password)

    if error is None:
        try:
            user = User(username=username)
            user.set_password(password)

            db.session.add(user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            error = f"User '{username}' already registered!"
        else:
            return '', 201

    return jsonify({"error": error}), 422


@app.route('/api/login', methods=["POST"])
def login():
    username = request.form['username']
    password = request.form['password']
    error = None
    user = None

    error = checkValidUsername(username) or checkValidPassword(password)

    if error is None:
        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            error = 'Incorrect Login!'

    if error is None:
        return jsonify({"user": {"id": user.id, "username": user.username}}), 200

    return jsonify({"error": error}), 422

    
# Creates tables and starts app
with app.app_context():
    db.create_all()
