"""Simple test to verify authentication flow."""
import sys
sys.path.insert(0, '.')

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import models
from app.config import settings
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User
from app.core.security import create_access_token
import uuid

# Setup
db_file = 'test_auth_flow.sqlite3'
engine = create_engine(
    f'sqlite:///{db_file}',
    connect_args={'check_same_thread': False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = _override_get_db

try:
    with TestClient(app) as test_client:
        # Test 1: Missing token
        print('Test 1: Missing token')
        res = test_client.get('/api/v1/users/me')
        print(f'  Status: {res.status_code} (expected 401)')
        
        # Test 2: Valid token
        print('Test 2: Register and valid token')
        res = test_client.post(
            '/api/v1/auth/register',
            json={'full_name': 'Test User', 'email': 'test@example.com', 'password': 'StrongPassword123!'}
        )
        print(f'  Register: {res.status_code}')
        token = res.json()['data']['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Get user
        res = test_client.get('/api/v1/users/me', headers=headers)
        print(f'  Get me: {res.status_code}')
        if res.status_code == 200:
            data = res.json()['data']
            print(f'  Email: {data.get("email")}')
            print(f'  Full name: {data.get("full_name")}')
        
        # Test 3: Inactive user
        print('Test 3: Inactive user')
        from sqlalchemy.orm import Session as ORM_Session
        with ORM_Session(engine) as db:
            user = db.execute(select(User).where(User.email == 'test@example.com')).scalar_one()
            user.is_active = False
            db.commit()
        
        res = test_client.get('/api/v1/users/me', headers=headers)
        print(f'  Inactive get me: {res.status_code} (expected 403)')
        
        # Test 4: Expired token
        print('Test 4: Expired token')
        expired = create_access_token(subject=str(uuid.uuid4()), expires_minutes=-5)
        res = test_client.get(
            '/api/v1/users/me',
            headers={'Authorization': f'Bearer {expired}'}
        )
        print(f'  Expired token: {res.status_code} (expected 401)')
        
        # Test 5: Ghost user (valid token, nonexistent user)
        print('Test 5: Ghost user')
        ghost = create_access_token(subject=str(uuid.uuid4()), expires_minutes=5)
        res = test_client.get(
            '/api/v1/users/me',
            headers={'Authorization': f'Bearer {ghost}'}
        )
        print(f'  Ghost user: {res.status_code} (expected 401)')
        
finally:
    import os
    app.dependency_overrides.clear()
    if os.path.exists(db_file):
        os.remove(db_file)

print('\nAll basic tests completed!')
