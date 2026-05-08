from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    gender = db.Column(db.String(80), nullable=False)
    gender_probability = db.Column(db.Float, nullable=False)
    sample_size = db.Column(db.Integer, nullable=False)
    age = db.Column(db.Integer, nullable=True)
    age_group = db.Column(db.String(80), nullable=True)
    country_id = db.Column(db.String(80), nullable=True)
    country_probability = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)