import unittest
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Force testing database if needed, or use the dev one
from app import create_app
from app.models import db, User, Profile, Setting, Memory, JournalEntry

class TestingConfig:
    SECRET_KEY = 'testing-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'testing-jwt-secret-key'
    GROQ_API_KEY = ''

class ChroniTwinTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation_and_password_hashing(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('mysecret')
        db.session.add(user)
        db.session.commit()
        
        self.assertIsNotNone(user.id)
        self.assertTrue(user.check_password('mysecret'))
        self.assertFalse(user.check_password('wrongpass'))

    def test_registration_endpoint(self):
        response = self.client.post('/api/auth/register', json={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123'
        })
        data = json.loads(response.data.decode())
        self.assertEqual(response.status_code, 201)
        self.assertTrue(data['success'])
        self.assertIn('access_token', data)
        self.assertEqual(data['user']['username'], 'newuser')

        # Verify profile and settings were created automatically
        user = User.query.filter_by(email='new@example.com').first()
        self.assertIsNotNone(user.profile)
        self.assertIsNotNone(user.settings)
        self.assertEqual(user.profile.avatar, '🧠')
        self.assertTrue(user.settings.ai_insights)

    def test_login_endpoint(self):
        # Create user
        user = User(username='loginuser', email='login@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

        # Test login
        response = self.client.post('/api/auth/login', json={
            'email': 'login@example.com',
            'password': 'password123'
        })
        data = json.loads(response.data.decode())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIn('access_token', data)

    def test_profile_retrieval_and_update(self):
        # Create user & auth token
        user = User(username='profileuser', email='profile@example.com')
        user.set_password('password123')
        profile = Profile(user_id=user.id, bio='Old bio', avatar='🧠')
        user.profile = profile
        db.session.add(user)
        db.session.commit()

        # Login to get token
        login_res = self.client.post('/api/auth/login', json={
            'email': 'profile@example.com',
            'password': 'password123'
        })
        token = json.loads(login_res.data.decode())['access_token']

        # Get Profile
        res = self.client.get('/api/profile', headers={'Authorization': f'Bearer {token}'})
        data = json.loads(res.data.decode())
        self.assertEqual(res.status_code, 200)
        self.assertEqual(data['bio'], 'Old bio')

        # Update Profile
        res = self.client.put('/api/profile', headers={'Authorization': f'Bearer {token}'}, json={
            'username': 'updateduser',
            'bio': 'New bio',
            'avatar': '🤖'
        })
        data = json.loads(res.data.decode())
        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['user']['username'], 'updateduser')
        self.assertEqual(data['user']['profile']['bio'], 'New bio')
        self.assertEqual(data['user']['profile']['avatar'], '🤖')

    def test_journal_creation(self):
        user = User(username='journaluser', email='journal@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

        login_res = self.client.post('/api/auth/login', json={
            'email': 'journal@example.com',
            'password': 'password123'
        })
        token = json.loads(login_res.data.decode())['access_token']

        # Add Journal
        res = self.client.post('/api/journal', headers={'Authorization': f'Bearer {token}'}, json={
            'date': '2026-06-26',
            'mood': '😊',
            'text': 'Today was an amazing day of testing.'
        })
        data = json.loads(res.data.decode())
        self.assertEqual(res.status_code, 201)
        self.assertTrue(data['success'])
        self.assertEqual(data['entry']['mood'], '😊')

        # Get Journals
        res = self.client.get('/api/journal', headers={'Authorization': f'Bearer {token}'})
        entries = json.loads(res.data.decode())
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['text'], 'Today was an amazing day of testing.')

if __name__ == '__main__':
    unittest.main()
