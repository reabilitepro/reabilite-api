from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    first_name = db.Column(db.String(80), nullable=True)
    last_name = db.Column(db.String(80), nullable=True)
    date_of_birth = db.Column(db.String(80), nullable=True)
    phone_number = db.Column(db.String(20), unique=True, nullable=True)
    # Anamnese will be a separate model in the future
    # For now, we can add a JSON field
    anamnese = db.Column(db.JSON, nullable=True)
    events = db.relationship('ClinicalEvent', backref='patient', lazy=True)


    def __repr__(self):
        return f'<Patient {self.username}>'

class HealthcareProfessional(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f'<HealthcareProfessional {self.username}>'

class ClinicalEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    event_type = db.Column(db.String(80), nullable=False)
    data = db.Column(db.JSON, nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<ClinicalEvent {self.id}>'
