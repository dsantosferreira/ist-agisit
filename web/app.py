import os
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, make_response, Response, session, g, redirect, url_for, flash
from sqlalchemy import create_engine, MetaData
from prometheus_client import Gauge, CollectorRegistry, multiprocess, generate_latest, CONTENT_TYPE_LATEST, REGISTRY
from prometheus_flask_exporter import PrometheusMetrics

load_dotenv()

AUTH_ADDR = os.getenv("AUTH_ADDR")
AUTH_PORT = os.getenv("AUTH_PORT")
GROUP_ADDR = os.getenv("GROUP_ADDR")
GROUP_PORT = os.getenv("GROUP_PORT")
MESSAGE_ADDR = os.getenv("MESSAGE_ADDR")
MESSAGE_PORT = os.getenv("MESSAGE_PORT")
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

app = Flask(__name__)
# TODO: setup .env file when deploying
# app.config['SECRET_KEY'] = secrets.token_hex(24)
app.config['SECRET_KEY'] = FLASK_SECRET_KEY

registry = CollectorRegistry()
multiprocess.MultiProcessCollector(registry)

for collector in REGISTRY._collector_to_names:
    registry.register(collector)

logged_in_users_gauge = Gauge("app_logged_in_users_total", "Number of users currently logged in")

def validateSession():
    token = session.get('session_token')
    if not token:
        return None

    res = requests.post(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/session/validate",
                        data={"session_token": token})
    if res.ok and res.json().get("valid"):
        return res.json()["user"]
    else:
        session.clear()
        return None

@app.route("/")
def index():
    if validateSession():
        return render_template("message_page.html")
    else:
        return redirect(url_for("login"))


@app.route("/messages/<int:group_id>")
def get_messages(group_id):
    user = validateSession()
    if not user:
        return redirect(url_for("login"))

    data = {"user_id": user["id"]}
    res = requests.get(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/messages/{group_id}", data=data)
    
    return render_template("messages/message_area.html", messages=res.json()["messages"], group_id=res.json()["group_id"], user_id=res.json()["user_id"])

@app.route("/messages/recent/<int:group_id>")
def get_new_messages(group_id):
    user = validateSession()
    if not user:
        return redirect(url_for("login"))
    
    userId = user["id"]
    res = requests.get(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/messages/recent/{group_id}/{userId}")
    
    return render_template("messages/messages.html", messages=res.json()["messages"], group_id=res.json()["group_id"])

# Add timestamp
@app.route("/message", methods=["POST"])
def new_message():
    if not validateSession():
        return redirect(url_for("login"))

    data = {"message": request.form["message"], "user_id": request.form["user_id"], "group_id": request.form["group_id"]}
    res = requests.post(f"http://{MESSAGE_ADDR}:{MESSAGE_PORT}/api/message", data=data)
    
    return render_template("messages/new_message.html", messages=res.json()["messages"], group_id=res.json()["group_id"], user_id=res.json()["user_id"])

@app.route("/groups")
def search_groups():
    user = validateSession()
    if not user:
        return redirect(url_for("login"))
    
    params = {"group_search": request.args.get("group_search", ""), "active_group": request.args.get("active_group", "")}
    userId = user["id"]
    res = requests.get(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/groups/{userId}", params=params)
    groups = res.json()["groups"]

    return render_template("groups/group_list.html", groups=groups)

@app.route("/new_chat_modal")
def get_new_chat_modal():
    user = validateSession()
    if not user:
        return redirect(url_for("login"))
    
    return render_template("groups/new_chat_modal.html", user=user["id"])

@app.route("/chat", methods=["POST"])
def create_new_chat():
    user = validateSession()

    if not user:
        return redirect(url_for("login"))

    data = {"me": user["id"], "my_username": user["username"], "user": request.form["user"]}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/chat", data=data)
    
    if res.ok:
        return render_template("groups/group_entry.html", swap=res.json()["swap"], group=res.json()["group"])
    else:
        error = res.json()["error"]
        return render_template("groups/new_chat_form.html", submit_error=error)

@app.route("/new_group_modal")
def get_new_group_modal():
    user = validateSession()
    if not user:
        return redirect(url_for("login"))
    
    return render_template("groups/new_group_modal.html", user=user["id"])

@app.route("/user/modal", methods=["POST"])
def add_user_input():
    if not validateSession():
        return redirect(url_for("login"))
    
    data = {"user": request.form["user"], "group_users": request.form.getlist("group_users")}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/user/modal", data=data)
    json = res.json()

    if res.ok:
        return render_template("groups/add_user_to_group.html", success=json["success"], new_user=json["new_user"])
    else:
        error = json["error"]
        return render_template("groups/add_user_error.html", add_user_error=error)


@app.route("/group", methods=["POST"])
def create_group():
    user = validateSession()
    if not user:
        return redirect(url_for("login"))
    
    data = {"group_name": request.form["group_name"], "group_users": request.form.getlist("group_users")}
    res = requests.post(f"http://{GROUP_ADDR}:{GROUP_PORT}/api/group", data=data)

    if res.ok:
        json = res.json()
        return render_template("groups/group_entry.html", swap=json["swap"], group=json["group"]), 200
    else:
        error = res.json()["submit_error"]
        return render_template("groups/new_group_form.html", submit_error=error, user=user["id"]), 422
    
# AUTH
@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == 'POST':
        data = {"username": request.form['username'], "password": request.form['password']}
        res = requests.post(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/register", data=data)
        if not res.ok:
            error = res.json()["error"]
            flash(error)
            return render_template("auth/register.html")
        
        flash("User successfully registered!")
        return redirect(url_for("login"))
    else:
        return render_template("auth/register.html")

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == 'POST':
        data = {"username": request.form['username'], "password": request.form['password']}
        res = requests.post(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/login", data=data)

        if res.ok:
            auth_data = res.json()
            session.clear()
            session.permanent = True
            session['session_token'] = auth_data["session_token"]

            logged_in_users_gauge.inc()
            return redirect(url_for("index"))

        flash(res.json().get("error", "Login failed"))
        return render_template("auth/login.html")

    return render_template("auth/login.html")

@app.route('/logout')
def logout():
    token = session.get('session_token')
    if token:
        requests.post(f"http://{AUTH_ADDR}:{AUTH_PORT}/api/logout", data={"session_token": token})
        logged_in_users_gauge.dec()

    session.clear()
    return redirect(url_for('login'))


@app.route("/metrics")
def metrics():
    data = generate_latest(registry)
    return Response(data, mimetype=CONTENT_TYPE_LATEST)
