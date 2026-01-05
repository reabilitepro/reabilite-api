import unittest
import json
from src.app import create_app
from src.models import db, Patient

class ProfilesTestCase(unittest.TestCase):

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

    def test_get_profile_success(self):
        # Register and log in to get a token
        self.client.post('/register',
                         data=json.dumps({
                             'user_type': 'patient',
                             'username': 'testpatient',
                             'password': 'password'
                         }),
                         content_type='application/json')
        login_response = self.client.post('/login',
                                          data=json.dumps({
                                              'user_type': 'patient',
                                              'username': 'testpatient',
                                              'password': 'password'
                                          }),
                                          content_type='application/json')
        token = json.loads(login_response.data)['token']

        # Access the protected profile route with the token
        response = self.client.get('/patient/profile',
                                   headers={'x-access-token': token})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['username'], 'testpatient')
        self.assertEqual(data['event_history'], [])

    def test_get_profile_with_event_history(self):
        # Register and log in to get a token
        self.client.post('/register',
                         data=json.dumps({
                             'user_type': 'patient',
                             'username': 'testpatient',
                             'password': 'password'
                         }),
                         content_type='application/json')
        login_response = self.client.post('/login',
                                          data=json.dumps({
                                              'user_type': 'patient',
                                              'username': 'testpatient',
                                              'password': 'password'
                                          }),
                                          content_type='application/json')
        token = json.loads(login_response.data)['token']

        # Submit a triage event
        self.client.post('/triage/submit',
                         headers={'x-access-token': token},
                         data=json.dumps({
                             'event_type': 'symptom_report',
                             'data': {'symptom': 'headache'}
                         }),
                         content_type='application/json')

        # Access the protected profile route with the token
        response = self.client.get('/patient/profile',
                                   headers={'x-access-token': token})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['event_history']), 1)
        self.assertEqual(data['event_history'][0]['event_type'], 'symptom_report')

    def test_get_profile_unauthorized(self):
        response = self.client.get('/patient/profile')
        self.assertEqual(response.status_code, 401)

    def test_get_profile_invalid_token(self):
        response = self.client.get('/patient/profile',
                                   headers={'x-access-token': 'invalidtoken'})
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    unittest.main()
