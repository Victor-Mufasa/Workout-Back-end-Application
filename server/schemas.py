from marshmallow import (
    Schema, fields, validate, validates, validates_schema,
    ValidationError, post_load, EXCLUDE,
)
from models import Exercise, Workout, WorkoutExercise

VALID_CATEGORIES = ["Strength", "Cardio", "Flexibility", "Balance", "HIIT"]


class ExerciseSchema(Schema):
    """Input: create/update an Exercise."""

    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(VALID_CATEGORIES),
    )
    equipment_needed = fields.Bool(load_default=False)

    class Meta:
        unknown = EXCLUDE

    @validates("name")
    def strip_name(self, value, **kwargs):
        stripped = value.strip()
        if not stripped:
            raise ValidationError("Name cannot be blank.")
        return stripped

    @post_load
    def make_exercise(self, data, **kwargs):
        return Exercise(**data)


class ExerciseReadSchema(Schema):
    """Output: read an Exercise."""

    id = fields.Int()
    name = fields.Str()
    category = fields.Str()
    equipment_needed = fields.Bool()


class WorkoutSchema(Schema):
    """Input: create/update a Workout."""

    id = fields.Int(dump_only=True)
    date = fields.Date(load_default=None, allow_none=True)
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(min=1, max=1440),
    )
    notes = fields.Str(
        allow_none=True,
        validate=validate.Length(max=255),
    )

    class Meta:
        unknown = EXCLUDE

    @post_load
    def make_workout(self, data, **kwargs):
        return Workout(**data)


class WorkoutReadSchema(Schema):
    """Output: read a Workout with nested exercises (stretch)."""

    id = fields.Int()
    date = fields.Date()
    duration_minutes = fields.Int()
    notes = fields.Str()
    workout_exercises = fields.Nested("WorkoutExerciseReadSchema", many=True)


class WorkoutExerciseSchema(Schema):
    """Input: create a WorkoutExercise."""

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(required=True)
    exercise_id = fields.Int(required=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))

    class Meta:
        unknown = EXCLUDE

    @validates_schema
    def check_at_least_one_metric(self, data, **kwargs):
        if not data.get("reps") and not data.get("duration_seconds"):
            raise ValidationError(
                "Provide at least one of 'reps' or 'duration_seconds'.",
                field_name="reps",
            )

    @post_load
    def make_workout_exercise(self, data, **kwargs):
        return WorkoutExercise(**data)


class WorkoutExerciseReadSchema(Schema):
    """Output: read a WorkoutExercise with its nested exercise."""

    id = fields.Int()
    reps = fields.Int()
    duration_seconds = fields.Int()
    exercise = fields.Nested("ExerciseReadSchema")