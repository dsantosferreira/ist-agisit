from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import json
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key = True)

    username = db.Column(db.String(20), unique = True, nullable = False)

    password_hash = db.Column(db.String(256), nullable = False)

    salt = db.Column(db.String(32), nullable = False)


    def set_password(self, password):
        self.salt = secrets.token_hex(16)
        self.password_hash = generate_password_hash(password + self.salt)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password + self.salt)
    
    def toDict(self):
        return {"id": self.id, "username": self.username, "password_hash": self.password_hash, "salt": self.salt}
    

class DBSessions(db.Model):
    __tablename__ = 'sessions_table'
    
    #TODO: Check size
    id = db.Column(db.String(128), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    created_at = db.Column(db.DateTime, nullable=False)

    expired = db.Column(db.Boolean, default=False, nullable=False)
    # TODO: Implement? session data, expiration date and last access
    # For now sessions are permanent