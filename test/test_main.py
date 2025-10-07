

from fastapi.testclient import TestClient
from ..main import  app
from todoApp.test.test_db import override_get_db, Base, engine


from fastapi import  status

client = TestClient(app)


def test_health_check () :
    resp = client.get('/healthy')
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"status": "healthy"}  # <- call json()