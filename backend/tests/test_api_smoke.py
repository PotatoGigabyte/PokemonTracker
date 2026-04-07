from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['ok'] is True


def test_dashboard_shape():
    r = client.get('/dashboard')
    assert r.status_code == 200
    body = r.json()
    assert 'summary' in body
    assert 'biggest_movers' in body
    assert 'source_performance' in body
