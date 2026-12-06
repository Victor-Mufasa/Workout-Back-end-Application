from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from datetime import date

metadata = MetaData()
db = SQLAlchemy(metadata=metadata)

class Excercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, default=False)
