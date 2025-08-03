import pytest
from app import app
from models.user import User
from werkzeug.security import generate_password_hash

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for testing
    
    # Set up test data
    with app.app_context():
        # Clear existing data
        conn = User.get_db_connection()
        conn.execute("DELETE FROM users")
        
        # Add test user
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            ("Test User", "test@example.com", generate_password_hash("testpass"))
        )
        conn.commit()
        conn.close()
    
    with app.test_client() as client:
        yield client

def test_home_page(client):
    """Test the home/health check endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    assert response.json == {"status": "healthy"}

def test_get_all_users(client):
    """Test getting all users"""
    response = client.get('/users')
    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert len(response.json) == 1  # We inserted 1 test user

def test_get_specific_user(client):
    """Test getting a specific user"""
    # First get a user ID that exists
    users = client.get('/users').json
    user_id = users[0]['id']
    
    # Test existing user
    response = client.get(f'/user/{user_id}')
    assert response.status_code == 200
    assert response.json['id'] == user_id
    
    # Test non-existent user
    response = client.get('/user/9999')
    assert response.status_code == 404

def test_create_user(client):
    """Test user creation"""
    new_user = {
        "name": "New User",
        "email": "new@example.com",
        "password": "newpassword123"
    }
    
    # Successful creation
    response = client.post('/users', json=new_user)
    assert response.status_code == 201
    assert 'id' in response.json
    
    # Test duplicate email
    response = client.post('/users', json=new_user)
    assert response.status_code == 409
    
    # Test invalid data
    bad_users = [
        {"name": "", "email": "bad@example.com", "password": "pass"},  # Empty name
        {"name": "Bad", "email": "not-an-email", "password": "pass"},  # Invalid email
        {"name": "Bad", "email": "bad@example.com", "password": ""},   # Empty password
        {}  # Empty data
    ]
    
    for bad_user in bad_users:
        response = client.post('/users', json=bad_user)
        assert response.status_code == 400

def test_update_user(client):
    """Test user updates"""
    # Get existing user
    user_id = client.get('/users').json[0]['id']
    
    # Successful update
    update_data = {"name": "Updated Name"}
    response = client.put(f'/user/{user_id}', json=update_data)
    assert response.status_code == 200
    assert response.json['name'] == "Updated Name"
    
    # Test invalid updates
    bad_updates = [
        ({"name": ""}, "Name cannot be empty"),  # Empty name
        ({"email": "not-an-email"}, "Invalid email format"),  # Invalid email
        ({}, "No valid fields to update")  # Empty data
    ]
    
    for bad_update, error_msg in bad_updates:
        response = client.put(f'/user/{user_id}', json=bad_update)
        assert response.status_code == 400
        assert error_msg in response.json['error']
    
    # Test non-existent user
    response = client.put('/user/9999', json={"name": "Test"})
    assert response.status_code == 404

def test_delete_user(client):
    """Test user deletion"""
    # Get existing user
    user_id = client.get('/users').json[0]['id']
    
    # Successful deletion
    response = client.delete(f'/user/{user_id}')
    assert response.status_code == 200
    
    # Verify deletion
    response = client.get(f'/user/{user_id}')
    assert response.status_code == 404
    
    # Test non-existent user
    response = client.delete('/user/9999')
    assert response.status_code == 404

def test_search_users(client):
    """Test user search"""
    # Add another test user for searching
    client.post('/users', json={
        "name": "Alice Wonderland",
        "email": "alice@example.com",
        "password": "alice123"
    })
    
    # Test search
    response = client.get('/search?name=Alice')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert "Alice" in response.json[0]['name']
    
    # Test empty search
    response = client.get('/search')
    assert response.status_code == 400

def test_login(client):
    """Test login functionality"""
    # Test successful login
    response = client.post('/login', json={
        "email": "test@example.com",
        "password": "testpass"
    })
    assert response.status_code == 200
    assert response.json['status'] == "success"
    
    # Test failed login
    bad_logins = [
        {"email": "test@example.com", "password": "wrongpass"},  # Wrong password
        {"email": "nonexistent@example.com", "password": "testpass"},  # Wrong email
        {"email": "", "password": "testpass"},  # Empty email
        {"password": "testpass"},  # Missing email
        {}  # Empty data
    ]
    
    for bad_login in bad_logins:
        response = client.post('/login', json=bad_login)
        assert response.status_code in (400, 401)