from fastapi.testclient import TestClient

from main import app
from core.inventory import reset_products
from core.sales import reset_sales
from core.khata import reset_khata

client = TestClient(app)

def setup_function():
    reset_products()
    reset_sales()
    reset_khata()

def test_health_and_exact_tools():
    health = client.get("/health")
    assert health.status_code == 200
    tools = client.get("/tools")
    assert tools.status_code == 200
    assert tools.json()["count"] == 4
    assert len(tools.json()["tools"]) == 4

def test_api_pending_approval_and_stock_change():
    response = client.post("/chat", json={"message": "Bill 2 kg rice and 3 soaps", "language": "en", "session_id": "api"})
    assert response.status_code == 200
    data = response.json()
    assert data["bill_card"]["total"] == 225
    before = client.get("/stock").json()["products"][0]["quantity"]
    decision = client.post("/approve", json={"bill_id": data["bill_card"]["bill_id"], "decision": "yes"})
    assert decision.status_code == 200
    after = client.get("/stock").json()["products"][0]["quantity"]
    assert after == before - 2

def test_api_duplicate_approval_blocked():
    response = client.post("/chat", json={"message": "Bill 1 kg rice", "language": "en", "session_id": "dup"})
    bill_id = response.json()["bill_card"]["bill_id"]
    assert client.post("/approve", json={"bill_id": bill_id, "decision": "yes"}).status_code == 200
    duplicate = client.post("/approve", json={"bill_id": bill_id, "decision": "yes"})
    assert duplicate.status_code == 409

def test_api_reject_and_reset():
    response = client.post("/chat", json={"message": "Bill 1 kg rice", "language": "en", "session_id": "reject"})
    bill_id = response.json()["bill_card"]["bill_id"]
    assert client.post("/approve", json={"bill_id": bill_id, "decision": "no"}).status_code == 200
    reset = client.post("/demo-reset")
    assert reset.status_code == 200
    assert reset.json()["products"] == 20

def test_api_invalid_photo():
    response = client.post("/photo", files={"file": ("fake.txt", b"not an image", "text/plain")})
    assert response.status_code == 400
