from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates
from datetime import date

metadata = MetaData()
db = SQLAlchemy(metadata=metadata)

class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, default=False)

    workout_exercises = db.relationship('WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan')

    __table_args__ = (
        UniqueConstraint('name', 'category', name='uq_exercise_name_category'),
    )

    @validates('name')
    def validate_name(self, key, value):
        if not value or not value.strip():
            raise ValueError("Exercise name cannot be blank.")
        return value

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "equipment_needed": self.equipment_needed,
        }

class Workout(db.Model):
    __tablename__ = 'workouts'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, default=date.today)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.String(255))

    workout_exercises = db.relationship('WorkoutExercise', back_populates='workout', cascade='all, delete-orphan')

    __table_args__ = (
        CheckConstraint(
            'duration_minutes > 0',
            name='ck_workout_duration_positive',
        ),
    )

    @validates('duration_minutes')
    def validate_duration_minutes(self, key, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("duration_minutes must be a positive integer.")
        return value

    def to_dict(self, include_exercises=False):
        data = {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "duration_minutes": self.duration_minutes,
            "notes": self.notes,
        }
        if include_exercises:
            data["workout_exercises"] = [we.to_dict() for we in self.workout_exercises]
        return data

    def __repr__(self):
        return f'<Workout {self.id}, {self.date}, {self.duration_minutes} min>'

class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship('Workout', back_populates='workout_exercises')
    exercise = db.relationship('Exercise', back_populates='workout_exercises')

    __table_args__ = (
        UniqueConstraint('workout_id', 'exercise_id', name='uq_workout_exercise'),
    )

    @validates('reps')
    def validate_reps(self, key, value):
        if value is None:
            return value  # Allow empty reps (for time-based exercises)
        if not isinstance(value, int) or value <= 0:
            raise ValueError("reps must be a positive integer.")
        return value

    @validates('duration_seconds')
    def validate_duration_seconds(self, key, value):
        if value is None:
            return value  # Allow empty duration (for rep-based exercises)
        if not isinstance(value, int) or value <= 0:
            raise ValueError("duration_seconds must be a positive integer.")
        return value

    def to_dict(self, include_exercise=False):
        data = {
            "id": self.id,
            "workout_id": self.workout_id,
            "exercise_id": self.exercise_id,
            "reps": self.reps,
            "duration_seconds": self.duration_seconds,
        }
        if include_exercise and self.exercise:
            data["exercise"] = self.exercise.to_dict()
        return data

    def __repr__(self):
        return f'<WorkoutExercise {self.id}, workout={self.workout_id}, exercise={self.exercise_id}>'