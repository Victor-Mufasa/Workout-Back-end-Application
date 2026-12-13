from marshmallow import (
    Schema, fields, validate, validates, validates_schema,
    ValidationError, post_load, EXCLUDE,
)
from models import Exercise, Workout, WorkoutExercise

VALID_CATEGORIES = ["Strength", "Cardio", "Flexibility", "Balance", "HIIT"]


class ExerciseSchema(Schema):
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
    def clean_name(self, value, **kwargs):
        stripped = value.strip()
        if not stripped:
            raise ValidationError("Name cannot be blank.")
        return stripped

    @post_load
    def make_exercise(self, data, **kwargs):
        return Exercise(**data)


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(load_default=None, allow_none=True)
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(min=1, max=1440),
    )
    notes = fields.Str(allow_none=True, validate=validate.Length(max=255))

    class Meta:
        unknown = EXCLUDE

    @validates("notes")
    def clean_notes(self, value, **kwargs):
        if value is None:
            return None
        return value.strip()

    @validates_schema
    def check_date_not_future(self, data, **kwargs):
        from datetime import date
        d = data.get("date")
        if d is not None and d > date.today():
            raise ValidationError(
                "Workout date cannot be in the future.",
                field_name="date",
            )

    @post_load
    def make_workout(self, data, **kwargs):
        return Workout(**data)


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(required=True)
    exercise_id = fields.Int(required=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))

    class Meta:
        unknown = EXCLUDE

    @validates_schema
    def check_metric(self, data, **kwargs):
        reps = data.get("reps")
        dur = data.get("duration_seconds")
        if reps is None and dur is None:
            raise ValidationError(
                "Provide at least one of 'reps' or 'duration_seconds'.",
                field_name="reps",
            )
        if reps is not None and dur is not None:
            raise ValidationError(
                "Provide only one of 'reps' or 'duration_seconds', not both.",
                field_name="reps",
            )

    @post_load
    def make_workout_exercise(self, data, **kwargs):
        return WorkoutExercise(**data)