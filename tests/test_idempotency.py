import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_idempotency_key_returns_same_id():
    payload = {"user_id":"idem_user","message":"hi","channels":["email"],"priority":"normal","idempotency_key":"abc-123"}
    res1 = client.post('/notifications', json=payload)
    assert res1.status_code == 200
    id1 = res1.json()['id']
    res2 = client.post('/notifications', json=payload)
    assert res2.status_code == 200
    id2 = res2.json()['id']
    assert id1 == id2
*** End Patch