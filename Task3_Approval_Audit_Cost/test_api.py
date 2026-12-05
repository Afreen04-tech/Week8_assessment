from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_approval_and_rejection():
    a=client.post("/request-send",json={"to":"person@example.com","subject":"Test"}).json()
    assert a["status"]=="PENDING"
    assert client.post(f"/pending-actions/{a['id']}/approve").json()["status"]=="APPROVED_EXECUTED"
    b=client.post("/request-send",json={"to":"person@example.com"}).json()
    assert client.post(f"/pending-actions/{b['id']}/reject").json()["status"]=="REJECTED"
def test_send_is_pending_before_approval():
    a=client.post("/request-send",json={"to":"x@example.com"}).json()
    assert a["status"]=="PENDING"
