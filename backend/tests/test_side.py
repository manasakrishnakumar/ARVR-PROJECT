from fastapi.testclient import TestClient

from app.main import app


def test_side_is_saved_and_defaults_to_left():
    with TestClient(app) as c:
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion"}).json()["side"] == "left"
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "side": "right"}).json()["side"] == "right"
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "side": "up"}).status_code == 422
