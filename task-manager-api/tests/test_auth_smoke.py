import os
import unittest

os.environ['JWT_SECRET'] = 'test-only-secret'

from app import app
from database import db
from models.user import User


class AuthSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    def test_missing_and_invalid_tokens_are_rejected(self):
        response = self.client.post('/tasks', json={'title': 'Protected task'})
        self.assertEqual(response.status_code, 401)

        response = self.client.post('/tasks', json={'title': 'Protected task'},
                                    headers={'Authorization': 'Bearer invalid'})
        self.assertEqual(response.status_code, 401)

    def test_login_issues_signed_token_for_valid_credentials(self):
        with app.app_context():
            user = User.query.filter_by(email='auth-smoke@example.com').first()
            if user is None:
                user = User(name='Auth Smoke', email='auth-smoke@example.com', active=True)
                user.set_password('smoke-password')
                db.session.add(user)
                db.session.commit()

        response = self.client.post('/login', json={
            'email': 'auth-smoke@example.com',
            'password': 'smoke-password'
        })
        self.assertEqual(response.status_code, 200)
        token = response.get_json()['token']
        self.assertEqual(len(token.split('.')), 3)
        self.assertFalse(token.startswith('fake-jwt-token-'))

        response = self.client.post('/tasks', json={'title': 'Protected task'},
                                    headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(response.status_code, 201)


if __name__ == '__main__':
    unittest.main()
