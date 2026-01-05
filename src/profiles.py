from flask import Blueprint, jsonify
from .auth import token_required

profiles = Blueprint('profiles', __name__)

@profiles.route('/patient/profile')
@token_required
def get_patient_profile(current_user):
    events = sorted([
        {
            'event_type': event.event_type,
            'data': event.data,
            'timestamp': event.timestamp.isoformat()
        } for event in current_user.events
    ], key=lambda e: e['timestamp'], reverse=True)

    patient_data = {
        'username': current_user.username,
        'first_name': current_user.first_name,
        'last_name': current_user.last_name,
        'date_of_birth': current_user.date_of_birth,
        'anamnese': current_user.anamnese,
        'event_history': events
    }
    return jsonify(patient_data)
