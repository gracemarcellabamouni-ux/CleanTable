from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__) 

app.config['SECRET_KEY']= '1234'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'  # SQLite for simplicity

db=SQLAlchemy(app)

from cleantab import routes 