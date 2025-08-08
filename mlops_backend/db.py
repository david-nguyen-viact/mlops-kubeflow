from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy_utils import database_exists, create_database
import os

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__, static_url_path='')

app.config['SECRET_KEY'] = 'super secret key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'mydatabase.db')

db = SQLAlchemy(app)


@app.before_first_request
def create_tables():
    db.create_all()
