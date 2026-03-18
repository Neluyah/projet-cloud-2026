import pytest
import sys
import os

# Ensure app module can be found
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.main import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index_route(client):
    """Test the index page loads."""
    rv = client.get('/')
    assert rv.status_code == 200
    assert b"Projet Cloud 2026 Dashboard" in rv.data

def test_events_api(client):
    """Test the events API endpoint."""
    rv = client.get('/api/events')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert isinstance(json_data, dict)
    assert 'items' in json_data
    assert isinstance(json_data['items'], list)

def test_news_api(client):
    """Test the news API endpoint."""
    rv = client.get('/api/news')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert isinstance(json_data, dict)
    assert 'items' in json_data
    assert isinstance(json_data['items'], list)

def test_faq_api(client):
    """Test the faq API endpoint."""
    rv = client.get('/api/faq')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert isinstance(json_data, dict)
    assert 'items' in json_data
    assert isinstance(json_data['items'], list)

def test_healthz(client):
    """Test the health check endpoint."""
    rv = client.get('/healthz')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert 'status' in json_data
    assert json_data['status'] == 'ok'

def test_readyz(client):
    """Test the readiness check endpoint."""
    rv = client.get('/readyz')
    # readiness can be 200 or 503 depending on storage configuration
    assert rv.status_code in [200, 503]
    json_data = rv.get_json()
    assert 'status' in json_data
