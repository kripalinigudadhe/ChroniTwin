import os
from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.models import db, User, Profile, ChatHistory
from flask_jwt_extended import create_access_token

app = create_app()

with app.app_context():
    # Find or create test user
    user = User.query.filter_by(email='test@example.com').first()
    if not user:
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.flush()
        
    if not user.profile:
        user.profile = Profile(user_id=user.id, bio='Reflective coder', avatar='🧠')
        db.session.add(user.profile)
        
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    print(f"Test Token generated: {token[:20]}...")

    client = app.test_client()
    print("Sending POST request to /api/chat...")
    response = client.post('/api/chat', 
                            headers={'Authorization': f'Bearer {token}'},
                            json={'message': 'Hello digital twin!'}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.get_data(as_text=True)}")
