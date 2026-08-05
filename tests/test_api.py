import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_and_get_notification():
    payload = {"user_id":"testuser","message":"hi","channels":["email"],"priority":"normal"}
    res = client.post('/notifications', json=payload)
    assert res.status_code == 200
    data = res.json()
    assert 'id' in data
    nid = data['id']
    # fetch status
    res2 = client.get(f'/notifications/{nid}')
    assert res2.status_code == 200
    j = res2.json()
    assert 'notification' in j
*** End Patch