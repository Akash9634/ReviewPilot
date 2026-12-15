from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_root_returns_api_name():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "ReviewPilot API"}


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_review_validation_returns_valid_request():
    payload = {"repository": "example/ReviewPilot-Demo-App", "pull_request_number": 42}

    response = client.post("/reviews/validate", json=payload)

    assert response.status_code == 200
    assert response.json() == payload


def test_review_validation_rejects_zero_pull_request_number():
    payload = {"repository": "example/ReviewPilot-Demo-App", "pull_request_number": 0}

    response = client.post("/reviews/validate", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "pull_request_number"]

def test_review_validation_rejects_no_repository_payload():
    payload = {"pull_request_number": 42}

    response = client.post("/reviews/validate", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "repository"]
