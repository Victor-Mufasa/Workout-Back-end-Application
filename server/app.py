from flask import Flask, request
from flask_migrate import Migrate
from flask_restful import Api, Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import ExerciseSchema, WorkoutSchema, WorkoutExerciseSchema

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "dev-secret"

db.init_app(app)
migrate = Migrate(app, db)
api = Api(app)


class WorkoutList(Resource):
    def get(self):
        workouts = Workout.query.all()
        return WorkoutSchema(many=True).dump(workouts), 200

    def post(self):
        try:
            workout = WorkoutSchema().load(request.get_json() or {})
        except ValidationError as err:
            return {"errors": err.messages}, 422

        try:
            db.session.add(workout)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return {"errors": str(err)}, 422
        except IntegrityError:
            db.session.rollback()
            return {"errors": "Integrity constraint failed"}, 409

        return WorkoutSchema().dump(workout), 201


class WorkoutDetail(Resource):
    def get(self, id):
        workout = db.session.get(Workout, id)
        if workout is None:
            return {"error": "Workout not found"}, 404
        data = WorkoutSchema().dump(workout)
        data["workout_exercises"] = [
            WorkoutExerciseSchema().dump(we) for we in workout.workout_exercises
        ]
        return data, 200

    def delete(self, id):
        workout = db.session.get(Workout, id)
        if workout is None:
            return {"error": "Workout not found"}, 404
        db.session.delete(workout)
        db.session.commit()
        return {"message": "Workout deleted"}, 200


class ExerciseList(Resource):
    def get(self):
        exercises = Exercise.query.all()
        return ExerciseSchema(many=True).dump(exercises), 200

    def post(self):
        try:
            exercise = ExerciseSchema().load(request.get_json() or {})
        except ValidationError as err:
            return {"errors": err.messages}, 422

        try:
            db.session.add(exercise)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return {"errors": str(err)}, 422
        except IntegrityError:
            db.session.rollback()
            return {"errors": "Exercise name+category already exists"}, 409

        return ExerciseSchema().dump(exercise), 201


class ExerciseDetail(Resource):
    def get(self, id):
        exercise = db.session.get(Exercise, id)
        if exercise is None:
            return {"error": "Exercise not found"}, 404
        data = ExerciseSchema().dump(exercise)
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
        return data, 200

    def delete(self, id):
        exercise = db.session.get(Exercise, id)
        if exercise is None:
            return {"error": "Exercise not found"}, 404
        db.session.delete(exercise)
        db.session.commit()
        return {"message": "Exercise deleted"}, 200


class WorkoutExerciseCreate(Resource):
    def post(self, workout_id, exercise_id):
        workout = db.session.get(Workout, workout_id)
        exercise = db.session.get(Exercise, exercise_id)
        if workout is None:
            return {"error": "Workout not found"}, 404
        if exercise is None:
            return {"error": "Exercise not found"}, 404

        payload = request.get_json() or {}
        payload["workout_id"] = workout.id
        payload["exercise_id"] = exercise.id

        try:
            we = WorkoutExerciseSchema().load(payload)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        try:
            db.session.add(we)
            db.session.commit()
        except ValueError as err:
            db.session.rollback()
            return {"errors": str(err)}, 422
        except IntegrityError:
            db.session.rollback()
            return {"errors": "This exercise is already attached to this workout"}, 409

        return WorkoutExerciseSchema().dump(we), 201


api.add_resource(WorkoutList, "/workouts")
api.add_resource(WorkoutDetail, "/workouts/<int:id>")
api.add_resource(ExerciseList, "/exercises")
api.add_resource(ExerciseDetail, "/exercises/<int:id>")
api.add_resource(
    WorkoutExerciseCreate,
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
)


if __name__ == "__main__":
    app.run(port=5555, debug=True)