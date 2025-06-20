
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from cleantab import db
from sqlalchemy import create_engine

class User(UserMixin, db.Model):

    """Attributes:
        username: Unique username for login
        email: User's email address
        password_hash: Securely hashed password
    """

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    buildings = db.relationship('Building', backref='admin', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):   
        return check_password_hash(self.password_hash, password)

class Building(db.Model):

    id= db.Column(db.Integer, primary_key=True)
    number= db.Column(db.Integer,unique = True, nullable=False)
    user_id= db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    students = db.relationship('Student', backref='building', lazy=True)

    def student_count(self):
        return len(self.students)

class Student(db.Model):

    id= db.Column(db.Integer, primary_key=True)
    first_name= db.Column(db.String(200), nullable=False)
    last_name= db.Column(db.String(80), nullable=False)
    building_id = db.Column(db.Integer, db.ForeignKey('building.id'), nullable=False)

class Table(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    number = db.Column(db.Integer,unique = True, nullable = False)
    user_id = db.Column(db.Integer, db.ForeignKey(User.id))
    html_content = db.Column(db.Text)