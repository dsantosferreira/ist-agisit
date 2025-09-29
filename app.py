from flask import Flask, request, redirect, url_for, flash, render_template, session, g
from models import db, User
import secrets
from sqlalchemy.exc import IntegrityError


app = Flask(__name__)

# TODO: Idk what to do with this
app.config['SECRET_KEY'] = secrets.token_hex(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:postgres@localhost/agi'
db.init_app(app)

@app.route("/")
def index():
    return render_template('index.html')

@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        error = None

        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'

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