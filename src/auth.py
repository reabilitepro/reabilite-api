import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from .models import db, Patient, HealthcareProfessional

auth = Blueprint('auth', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401

        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            if data['user_type'] == 'patient':
                current_user = db.session.get(Patient, data['id'])
            else:
                current_user = db.session.get(HealthcareProfessional, data['id'])
        except Exception as e:
            return jsonify({'message': 'Token is invalid!'}), 401

        return f(current_user, *args, **kwargs)

    return decorated

@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    user_type = data.get('user_type') # 'patient' or 'professional'
    username = data.get('username')
    password = data.get('password')
    phone_number = data.get('phone_number')

    if not all([user_type, username, password]):
        return jsonify({'message': 'Missing data'}), 400

    if user_type == 'patient':
        if Patient.query.filter_by(username=username).first():
            return jsonify({'message': 'User already exists'}), 409
        new_user = Patient(username=username,
                             password_hash=generate_password_hash(password),
                             phone_number=phone_number)
    elif user_type == 'professional':
        if HealthcareProfessional.query.filter_by(username=username).first():
            return jsonify({'message': 'User already exists'}), 409
        new_user = HealthcareProfessional(username=username, password_hash=generate_password_hash(password))
    else:
        return jsonify({'message': 'Invalid user type'}), 400


    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': 'User created successfully'}), 201

@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user_type = data.get('user_type')
    username = data.get('username')
    password = data.get('password')

    if not all([user_type, username, password]):
        return jsonify({'message': 'Missing data'}), 400

    user = None
    if user_type == 'patient':
        user = Patient.query.filter_by(username=username).first()
    elif user_type == 'professional':
        user = HealthcareProfessional.query.filter_by(username=username).first()
    else:
        return jsonify({'message': 'Invalid user type'}), 400

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'message': 'Please check your login details and try again'}), 401

    token = jwt.encode({
        'id': user.id,
        'user_type': user_type,
        'exp' : datetime.now(timezone.utc) + timedelta(minutes=30)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")

    return jsonify({'token' : token})
