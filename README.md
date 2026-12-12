# Workout Application Backend

## Table Of Contents

- [Description](#description)
- [Installation](#installation)
- [Run Instructions](#run-instructions)
- [API Endpoints](#api-endpoints)
- [Example Requests](#example-requests)
- [Project Structure](#project-structure)
- [License](#license)

## Description

A Flask REST API for tracking workouts and exercises. The API manages a library
of exercises (with category and equipment requirements) and lets users log
workouts, each of which is made up of one or more exercises with reps or
duration recorded per exercise.

The project demonstrates:

- **Flask + Flask-RESTful** for JSON endpoints
- **Flask-SQLAlchemy** for ORM models and relationships
- **Flask-Migrate (Alembic)** for schema migrations
- **Marshmallow** for request validation and response serialization
- **Three-layer validation**: API (Marshmallow) → model (`@validates`) → database
  (`UniqueConstraint`, `CheckConstraint`)

Relationships:

- A `Workout` has many `WorkoutExercise` rows
- An `Exercise` has many `WorkoutExercise` rows
- A `Workout` has many `Exercise`s through `WorkoutExercise`
- An `Exercise` has many `Workout`s through `WorkoutExercise`

## Installation

### Requirements

- Python 3.10+
- `pip`

### 1. Clone the repository

```bash
git clone git@github.com:Victor-Mufasa/Workout-Back-end-Application.git
cd Workout-Application-Backend
```

### 2. Install Dependencies with pip

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The key dependencies are:

- flask

- flask-restful

- flask-sqlalchemy

- flask-migrate

- marshmallow

- faker

### 3. Configure the database

The app uses SQLite by default. The URI is set in server/app.py:

```python
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
```

This resolves to server/instance/app.db

### 4. Run migrations

From the server/ directory:

```bash
cd server
flask db upgrade
```

### 5. Seed the database

The seed script clears existing rows and inserts sample exercises, workouts,
and workout-exercises.

```bash
python seed.py
```

## Run Instructions

Start the development server from the server/ directory:

```bash
python app.py
```

The API will be available at <http://localhost:5555>

### Quick Smoke test

```bash
curl -i http://localhost:5555/workouts
```

Expected response (200) if the DB is migrated and seeded:

```python
[]
```

(or a populated list, depending on whether you ran seed.py).

If you get the Werkzeug debugger page with no such table: workouts,
re-run flask db upgrade and python seed.py.

## API endpoints

### Workouts

GET /workouts - List all workouts.

GET /workouts/id - Show a single workout with its associated exercises (stretch goal). Returns 404 if not found.

POST /workouts - Create a workout. Required body: duration_minutes (int, 1–1440). Optional: date (YYYY-MM-DD, not in the future), notes (≤ 255 chars). Returns 201 on success.

DELETE /workouts/id - Delete a workout and cascade-delete its WorkoutExercise rows (stretch goal). Returns 404 if not found, 200 on success.

### Exercises

GET /exercises - List all exercises.

GET /exercises/id - Show a single exercise and its associated workouts (stretch goal). Returns 404 if not found.

POST /exercises - Create an exercise. Required body: name (2–100 chars, non-blank), category (one of Strength, Cardio, Flexibility, Balance, HIIT). Optional: equipment_needed (bool, default false). Returns 201 on success, 409 if (name, category) already exists.

DELETE /exercises/id - Delete an exercise and cascade-delete its WorkoutExercise rows (stretch goal). Returns 404 if not found, 200 on success.

### WorkoutExercises

POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises - Add an exercise to a workout. Body must include exactly one of reps (int ≥ 1) or duration_seconds (int ≥ 1). Returns 201 on success, 404 if either parent is missing, 409 if the pair is already linked, 422 for invalid payload.

### Error responses

All validation failures return HTTP 422 with a structured body:

```json
{ "errors": { "field_name": ["message"] } }
```

### Examples of 422:

Missing required fields (duration_minutes, name, category, workout_id, exercise_id)

- Wrong type (e.g. "duration_minutes": "abc")

- Out of range (e.g. duration_minutes: -5)

- Invalid enum (category: "Yoga")

- Blank or whitespace-only name

- Future workout date

- WorkoutExercise with neither or both of reps / duration_seconds

## Example Requests

### List Workouts

```bash
curl -i http://localhost:5555/workouts
```

### Show one workout with exercises

```bash
curl -i http://localhost:5555/workouts/1
```

### Create a workout

```bash
curl -i -X POST http://localhost:5555/workouts \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 45, "notes": "Morning session"}'
```

### Create an exercise

```bash
curl -i -X POST http://localhost:5555/exercises \
  -H "Content-Type: application/json" \
  -d '{"name": "Lunge", "category": "Strength", "equipment_needed": false}'
```

### Attach an exercise to a workout

```bash
curl -i -X POST \
  http://localhost:5555/workouts/1/exercises/2/workout_exercises \
  -H "Content-Type: application/json" \
  -d '{"reps": 12}'
```

### Delete

```bash
curl -i -X DELETE http://localhost:5555/workouts/2
curl -i -X DELETE http://localhost:5555/exercises/5
```

## Project Structure

```text
├── instance
│   └── app.db
├── LICENSE.md
├── README.md
├── requirements.txt
└── server
    ├── app.py
    ├── instance
    │   └── app.db
    ├── migrations
    │   ├── alembic.ini
    │   ├── env.py
    │   ├── __pycache__
    │   │   └── env.cpython-315.pyc
    │   ├── README
    │   ├── script.py.mako
    │   └── versions
    │       ├── 5de13feaf385_add_unique_and_check_constraints.py
    │       ├── 92d6f40b9f7a_fix_relationship_typos_and_duration_.py
    │       ├── 96d3da8e38b8_initial_migration.py
    │       ├── eafb506fe1ea_allow_nullable_reps_and_duration_seconds.py
    │       └── __pycache__
    │           ├── 5de13feaf385_add_unique_and_check_constraints.cpython-315.pyc
    │           ├── 92d6f40b9f7a_fix_relationship_typos_and_duration_.cpython-315.pyc
    │           ├── 96d3da8e38b8_initial_migration.cpython-315.pyc
    │           └── eafb506fe1ea_allow_nullable_reps_and_duration_seconds.cpython-315.pyc
    ├── models.py
    ├── __pycache__
    │   ├── app.cpython-315.pyc
    │   ├── models.cpython-315.pyc
    │   └── schemas.cpython-315.pyc
    ├── schemas.py
    └── seed.py
```

## License

MIT License

Copyright © 2026 Victor Kipkemboi

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
