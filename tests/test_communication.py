import unittest
from unittest.mock import patch
from src.app import create_app
from src.models import db, Patient, ClinicalEvent

class CommunicationTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
            # Create a patient with a phone number
            patient = Patient(username='testpatient',
                              password_hash='password',
                              phone_number='+15551234567')
            db.session.add(patient)
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_sms_reply_registered_patient(self):
        response = self.client.post('/sms',
                                    data={
                                        'From': '+15551234567',
                                        'Body': '1'
                                    })
        self.assertEqual(response.status_code, 200)
        self.assertIn('Thank you for your report', str(response.data))
        with self.app.app_context():
            event = ClinicalEvent.query.first()
            self.assertIsNotNone(event)
            self.assertEqual(event.event_type, 'pain')

    def test_sms_reply_unregistered_patient(self):
        response = self.client.post('/sms',
                                    data={
                                        'From': '+15557654321',
                                        'Body': '1'
                                    })
        self.assertEqual(response.status_code, 200)
        self.assertIn('not registered', str(response.data))

if __name__ == '__main__':
    unittest.main()
