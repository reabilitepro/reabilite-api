import unittest
import json
from src.app import create_app
from src.models import db, Patient

class AuthTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_patient_success(self):
        response = self.client.post('/register',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient',
                                        'password': 'password',
                                        'phone_number': '+15551234567'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 201)
        with self.app.app_context():
            patient = Patient.query.filter_by(username='testpatient').first()
            self.assertIsNotNone(patient)
            self.assertEqual(patient.phone_number, '+15551234567')

    def test_register_duplicate_user(self):
        # First registration should succeed
        self.client.post('/register',
                         data=json.dumps({
                             'user_type': 'patient',
                             'username': 'testpatient',
                             'password': 'password'
                         }),
                         content_type='application/json')
        # Second registration with the same username should fail
        response = self.client.post('/register',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient',
                                        'password': 'password'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 409)

    def test_register_missing_data(self):
        response = self.client.post('/register',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient'
                                        # Missing password
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_register_invalid_user_type(self):
        response = self.client.post('/register',
                                    data=json.dumps({
                                        'user_type': 'doctor', # Invalid type
                                        'username': 'testdoctor',
                                        'password': 'password'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_login_success(self):
        # First, register a user
        self.client.post('/register',
                         data=json.dumps({
                             'user_type': 'patient',
                             'username': 'testpatient',
                             'password': 'password'
                         }),
                         content_type='application/json')
        # Then, try to log in
        response = self.client.post('/login',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient',
                                        'password': 'password'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)

    def test_login_incorrect_password(self):
        self.client.post('/register',
                         data=json.dumps({
                             'user_type': 'patient',
                             'username': 'testpatient',
                             'password': 'password'
                         }),
                         content_type='application/json')
        response = self.client.post('/login',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient',
                                        'password': 'wrongpassword'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_login_user_not_found(self):
        response = self.client.post('/login',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'nonexistentuser',
                                        'password': 'password'
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_login_missing_data(self):
        response = self.client.post('/login',
                                    data=json.dumps({
                                        'user_type': 'patient',
                                        'username': 'testpatient'
                                        # Missing password
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()
