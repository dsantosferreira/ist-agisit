from flask import Flask, request, redirect, url_for, flash, render_template, session, g
from models import db, User
import secrets
from sqlalchemy.exc import IntegrityError


app = Flask(__name__)

# TODO: Idk what to do with this
app.config['SECRET_KEY'] = secrets.token_hex(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:postgres@localhost/agi'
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


# Routing

@app.route("/")
def index():
    return render_template('index.html')

@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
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
                return redirect(url_for("login"))

        flash(error)
    
    return render_template('auth/register.html')


@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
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
            session.clear()
            session['user_id'] = user.id
            
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))
    

@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')

    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(user_id)


# Creates tables and starts app
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)