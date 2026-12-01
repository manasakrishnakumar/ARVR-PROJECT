from fastapi.testclient import TestClient

from app.main import app


def _finish(c, sets, counted):
    s = c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": 1, "sets": sets}).json()
    reps = [{"index": i + 1, "label": "acceptable", "score": 1.0, "reliable": True, "counted": True} for i in range(counted)]
    assert c.post(f"/api/sessions/{s['id']}/repetitions", json=reps).status_code < 300
    return s, c.post(f"/api/sessions/{s['id']}/complete").json()


def test_sets_are_stored_and_default_to_one():
    with TestClient(app) as c:
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion"}).json()["sets"] == 1
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "sets": 3}).json()["sets"] == 3
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "sets": 9}).status_code == 422


def test_completion_counts_all_planned_sets():
    with TestClient(app) as c:
        _, all_sets = _finish(c, 3, 15)
        _, one_of_three = _finish(c, 3, 5)
        assert all_sets["recommendation"]["metrics"]["completion"] == 1.0
        assert abs(one_of_three["recommendation"]["metrics"]["completion"] - 1 / 3) < 1e-6
        assert one_of_three["recommendation"]["action"] != "increase"
