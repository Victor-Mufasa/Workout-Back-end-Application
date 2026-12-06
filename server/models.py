from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from datetime import date

metadata = MetaData()
db = SQLAlchemy(metadata=metadata)

class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, default=False)

    workout_excercises = db.relationship('WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan')

class Workout(db.Model):
    __tablename__ = 'workouts'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, default=date.today)
    duration_mintes = db.Column(db.Integer)
    notes = db.Column(db.String(255))

    workout_excercises = db.relationship('WorkoutExercise', back_populates='workout', cascade='all, delete-orphan')

class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship('Workout', back_populates='workout_exercises')

    exercise = db.relationship('Exercise', back_populates='workout_exercises')