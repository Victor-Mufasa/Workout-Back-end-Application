import random
from datetime import date, timedelta

from faker import Faker

from app import app
from models import db, Exercise, Workout, WorkoutExercise

fake = Faker()

with app.app_context():

    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    data = [
        ("Squat", "Strength", False),
        ("Bench Press", "Strength", True),
        ("Deadlift", "Strength", True),
        ("Push-up", "Strength", False),
        ("Plank", "Balance", False),
        ("Jumping Jacks", "Cardio", False),
        ("Burpee", "HIIT", False),
        ("Mountain Climber", "HIIT", False),
        ("Hamstring Stretch", "Flexibility", False),
        ("Downward Dog", "Flexibility", False),
    ]

    exercises = [
        Exercise(name=name, category=category, equipment_needed=equip)
        for name, category, equip in data
    ]
    db.session.add_all(exercises)
    db.session.commit()

    print('Excercises successfully saved')

    workouts = []
    for _ in range(5):
        workout = Workout(
            date=fake.date_between(
                start_date=date.today() - timedelta(days=30),
                end_date=date.today(),
            ),
            duration_minutes=random.choice([20, 30, 45, 60, 75]),
            notes=fake.sentence(nb_words=8),
        )
        workouts.append(workout)

    db.session.add_all(workouts)
    db.session.commit()

    workout_exercises = []
    for workout in workouts:
        # Each workout gets 2–4 distinct exercises
        chosen = random.sample(exercises, k=random.randint(2, 4))
        for exercise in chosen:
            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                reps=random.choice([8, 10, 12, 15]) if random.random() > 0.3 else None,
                duration_seconds=random.choice([30, 45, 60, 90]) if random.random() > 0.5 else None,
            )
            workout_exercises.append(we)

    db.session.add_all(workout_exercises)
    db.session.commit()

    print('seed complete')