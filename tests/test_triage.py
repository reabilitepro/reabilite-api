import unittest
import json
from src.app import create_app
from src.models import db

class TriageTestCase(unittest.TestCase):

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

    def test_submit_triage_event(self):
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
        response = self.client.post('/triage/submit',
                                    headers={'x-access-token': token},
                                    data=json.dumps({
                                        'event_type': 'symptom_report',
                                        'data': {'symptom': 'headache'}
                                    }),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 201)

if __name__ == '__main__':
    unittest.main()
