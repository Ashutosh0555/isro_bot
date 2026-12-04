from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def test_missing_question_is_rejected():
    response = client.post("/ask", json={})
    assert response.status_code == 422


def test_too_short_question_is_rejected():
    response = client.post("/ask", json={"question": "hi"})
    assert response.status_code == 422


def test_off_topic_question_finds_nothing():
    response = client.post("/ask", json={"question": "Who won the cricket world cup?"})
    assert response.status_code == 200
    assert response.json()["sources"] == []


def test_real_question_returns_sources():
    response = client.post("/ask", json={"question": "When was Oceansat-3 launched?"})
    assert response.status_code == 200
    assert len(response.json()["sources"]) > 0