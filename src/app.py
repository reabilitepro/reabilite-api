import os
from flask import Flask
from .models import db
from .auth import auth as auth_blueprint
from .profiles import profiles as profiles_blueprint
from .triage import triage as triage_blueprint
from .communication import communication as communication_blueprint

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///db.sqlite')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # register blueprints
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(profiles_blueprint)
    app.register_blueprint(triage_blueprint)
    app.register_blueprint(communication_blueprint)

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
