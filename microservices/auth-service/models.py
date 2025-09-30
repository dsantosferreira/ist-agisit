from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key = True)

    username = db.Column(db.String(20), unique = True, nullable = False)

    passwordHash = db.Column(db.String(128), nullable = False)

    salt = db.Column(db.String(32), nullable = False)


    def set_password(self, password):
        self.salt = secrets.token_hex(16)
        self.passwordHash = generate_password_hash(password + self.salt)

    def check_password(self, password):
        return check_password_hash(self.passwordHash, password + self.salt)