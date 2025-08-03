import pytest
from app.main import app
from app.database import get_db, init_db
from app.models import UrlMapping

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['DATABASE'] = ':memory:'
    
  
    init_db(app)
    
    with app.test_client() as client:
        with app.app_context():
            db = get_db()
            # Clear any existing data
            db.execute("DELETE FROM url_mappings")
            # Add test data
            UrlMapping.create(
                db=db,
                short_code='abc123',
                original_url='https://example.com',
                created_at='2023-01-01 00:00:00'
            )
            db.commit()
        yield client

def test_health_checks(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"healthy" in response.data
    
    response = client.get('/api/health')
    assert response.status_code == 200
    assert b"ok" in response.data

def test_shorten_url(client):
    # Test valid URL
    response = client.post('/api/shorten', json={'url': 'https://google.com'})
    assert response.status_code == 201
    assert 'short_code' in response.json
    
    # Test invalid URL
    response = client.post('/api/shorten', json={'url': 'not-a-url'})
    assert response.status_code == 400

def test_redirect(client):
    # Test valid redirect
    response = client.get('/abc123')
    assert response.status_code == 302
    
    # Test non-existent code
    response = client.get('/badcode')
    assert response.status_code == 404

def test_stats(client):
    # Test initial stats
    response = client.get('/api/stats/abc123')
    assert response.status_code == 200
    assert response.json['clicks'] == 0
    
    # Test stats after click
    client.get('/abc123')  # Increment click
    response = client.get('/api/stats/abc123')
    assert response.json['clicks'] == 1