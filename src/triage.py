from flask import Blueprint, request, jsonify
from .models import db, ClinicalEvent
from .auth import token_required

triage = Blueprint('triage', __name__)

@triage.route('/triage/submit', methods=['POST'])
@token_required
def submit_triage(current_user):
    data = request.get_json()
    event_type = data.get('event_type')
    event_data = data.get('data')

    if not event_type:
        return jsonify({'message': 'Missing event_type'}), 400

    new_event = ClinicalEvent(patient_id=current_user.id,
                              event_type=event_type,
                              data=event_data)
    db.session.add(new_event)
    db.session.commit()

    return jsonify({'message': 'Triage data submitted successfully'}), 201
