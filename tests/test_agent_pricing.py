from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_agent_uses_pricing_for_10_hour_package():
    response = client.post(
        "/businesses/1/agent/respond",
        json={
            "customer_name": "Sara",
            "customer_contact": "sara@example.com",
            "message": "Do you have a 10-hour package?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["response_source"] == "profile:pricing"
    assert "10-hour package" in data["agent_response"]
    assert data["needs_human_handoff"] is False