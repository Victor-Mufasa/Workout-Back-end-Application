from flask import Flask, make_response, jsonify
from flask_migrate import Migrate

from models import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ECHO'] = True

migrate = Migrate(app=app, db=db)

db.init_app(app=app)

@app.route('/')
def index():
    return make_response(jsonify({'message': 'Welcome to the Workout Backend app'}), 200)

if __name__ == '__main__':
    app.run(port=5555, debug=True)