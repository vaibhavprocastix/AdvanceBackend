import os
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

db_path=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','./db/app.db'))
DB_URI=f'sqlite:///{db_path}'

class User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    email=db.Column(db.String(120),unique=True,nullable=False)
    password=db.Column(db.String(256),nullable=False)