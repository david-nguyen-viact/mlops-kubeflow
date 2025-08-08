from db import db
import datetime
from sqlalchemy import DateTime


class AIModel(db.Model):
    __tablename__ = 'ai_models'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    path = db.Column(db.String(255))
    created_date = db.Column(DateTime, default=datetime.datetime.utcnow)

    def __init__(self, name, path):
        self.name = name
        self.path = path

    def __repr__(self):
        return '<Model %r>' % self.name
