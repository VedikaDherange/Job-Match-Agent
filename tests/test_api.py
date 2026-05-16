from fastapi.testclient import TestClient
from api.index import app
import pytest

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "ok"

def test_recommend_empty_resume():
    # Attempting to send empty resume should fail validation or 400
    response = client.post("/recommend", json={"resume_text": "   "})
    assert response.status_code == 400
    assert "detail" in response.json()

# Full integration tests would require mocking OpenAI and the ranking service.
# For simplicity in this assessment, we ensure the endpoints are wired up correctly.
