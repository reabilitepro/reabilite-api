from flask import Blueprint, request
from twilio.twiml.messaging_response import MessagingResponse
from .models import db, Patient, ClinicalEvent

communication = Blueprint('communication', __name__)

@communication.route("/sms", methods=['POST'])
def sms_reply():
    """Receive and parse incoming SMS messages."""
    from_number = request.form['From']
    body = request.form['Body']

    # Find the patient by their phone number
    patient = Patient.query.filter_by(phone_number=from_number).first()

    resp = MessagingResponse()

    if not patient:
        resp.message("This phone number is not registered with Reabilite.")
        return str(resp)

    # Simple parsing logic for the initial MVP
    # Example: "1" for pain, "2" for shortness of breath
    event_type = "unknown_symptom"
    if "1" in body:
        event_type = "pain"
    elif "2" in body:
        event_type = "shortness_of_breath"
    elif "3" in body:
        event_type = "contact_request"


    # Create a clinical event
    new_event = ClinicalEvent(patient_id=patient.id,
                              event_type=event_type,
                              data={'message_body': body})
    db.session.add(new_event)
    db.session.commit()

    resp.message("Thank you for your report. A healthcare professional will review it shortly.")
    return str(resp)
