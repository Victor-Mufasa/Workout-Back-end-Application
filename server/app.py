from flask import Flask, make_response, jsonify, request
from flask_migrate import Migrate
from flask_restful import Api, Resource

from models import db, Exercise, Workout, WorkoutExercise

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ECHO'] = True

migrate = Migrate(app=app, db=db)

db.init_app(app=app)

api = Api(app)

class WorkoutList(Resource):
    def get(self):
        workouts = Workout.query.all()
        return [w.to_dict() for w in workouts], 200

    def post(self):
        data = request.get_json() or {}
        try:
            workout = Workout(
                date=data.get("date"),
                duration_minutes=data.get("duration_minutes"),
                notes=data.get("notes"),
            )
            db.session.add(workout)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return {"error": str(err)}, 422
        except IntegrityError:
            db.session.rollback()
            return {"error": "Integrity constraint failed"}, 409

        return workout.to_dict(), 201

class WorkoutDetail(Resource):
    def get(self, id):
        """Show a single workout with its associated exercises (stretch)."""
        workout = db.session.get(Workout, id)
        if workout is None:
            return make_response(jsonify({"error": "Workout not found"}), 404)
        return make_response(jsonify(workout.to_dict(include_exercises=True)), 200)

    def delete(self, id):
        """Delete a workout and its associated WorkoutExercises (stretch)."""
        workout = db.session.get(Workout, id)
        if workout is None:
            return make_response(jsonify({"error": "Workout not found"}), 404)

        db.session.delete(workout)
        db.session.commit()
        return make_response(jsonify({"message": "Workout deleted"}), 200)

# /exercises

class ExerciseList(Resource):
    def get(self):
        """List all exercises."""
        exercises = Exercise.query.all()
        return make_response(jsonify([e.to_dict() for e in exercises]), 200)

    def post(self):
        """Create an exercise."""
        data = request.get_json() or {}
        try:
            exercise = Exercise(
                name=data.get("name"),
                category=data.get("category"),
                equipment_needed=data.get("equipment_needed", False),
            )
            db.session.add(exercise)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return make_response(jsonify({"error": str(err)}), 422)
        except IntegrityError:
            db.session.rollback()
            return make_response(jsonify({"error": "Exercise name+category already exists"}), 409)

        return make_response(jsonify(exercise.to_dict()), 201)

class ExerciseDetail(Resource):
    def get(self, id):
        """Show an exercise and its associated workouts (stretch)."""
        exercise = db.session.get(Exercise, id)
        if exercise is None:
            return make_response(jsonify({"error": "Exercise not found"}), 404)

        data = exercise.to_dict()
        data["workouts"] = [
            {
                "id": we.workout.id,
                "date": we.workout.date.isoformat() if we.workout.date else None,
                "duration_minutes": we.workout.duration_minutes,
                "reps": we.reps,
                "duration_seconds": we.duration_seconds,
            }
            for we in exercise.workout_exercises
        ]
        return make_response(jsonify(data), 200)

    def delete(self, id):
        """Delete an exercise and its associated WorkoutExercises (stretch)."""
        exercise = db.session.get(Exercise, id)
        if exercise is None:
            return make_response(jsonify({"error": "Exercise not found"}), 404)

        db.session.delete(exercise)   # cascade removes WorkoutExercises
        db.session.commit()
        return make_response(jsonify({"message": "Exercise deleted"}), 200)

class WorkoutExerciseCreate(Resource):
    def post(self, workout_id, exercise_id):
        """Add an exercise to a workout, including reps/sets/duration."""
        workout = db.session.get(Workout, workout_id)
        exercise = db.session.get(Exercise, exercise_id)

        if workout is None:
            return make_response(jsonify({"error": "Workout not found"}), 404)
        if exercise is None:
            return make_response(jsonify({"error": "Exercise not found"}), 404)

        data = request.get_json() or {}

        try:
            we = WorkoutExercise(
                workout_id=workout.id,
                exercise_id=exercise.id,
                reps=data.get("reps"),
                duration_seconds=data.get("duration_seconds"),
            )
            db.session.add(we)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return make_response(jsonify({"error": str(err)}), 422)
        except IntegrityError:
            db.session.rollback()
            return make_response(
                jsonify({"error": "This exercise is already attached to this workout"}),
                409,
            )

        return make_response(jsonify(we.to_dict(include_exercise=True)), 201)

api.add_resource(WorkoutList, "/workouts")
api.add_resource(WorkoutDetail, "/workouts/<int:id>")
api.add_resource(ExerciseList, "/exercises")
api.add_resource(ExerciseDetail, "/exercises/<int:id>")
api.add_resource(
    WorkoutExerciseCreate,
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
)


if __name__ == '__main__':
    app.run(port=5555, debug=True)