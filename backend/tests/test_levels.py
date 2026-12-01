from fastapi.testclient import TestClient

from app.main import app


def _user(c, name):
    r = c.post("/api/auth/register", json={"username": name, "password": "a-long-test-password-1"})
    assert r.status_code < 300, r.text
    token = r.json().get("token") or r.json().get("access_token")
    return {"Authorization": f"Bearer {token}"}


def _session(c, h, level, good):
    s = c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": level}, headers=h)
    assert s.status_code == 201, s.text
    n = 12
    reps = [{"index": i + 1, "label": "acceptable" if good else "insufficient_range", "score": 1.0 if good else 0.4, "reliable": True,
             "counted": good, "features": {"peak_progress": 0.9}} for i in range(n)]
    assert c.post(f"/api/sessions/{s.json()['id']}/repetitions", json=reps, headers=h).status_code < 300
    return c.post(f"/api/sessions/{s.json()['id']}/complete", headers=h).json()["recommendation"]


def _state(c, h):
    return c.get("/api/adaptation/state?exercise_id=elbow_flexion", headers=h).json()


def test_levels_two_and_three_are_locked_until_done_correctly():
    with TestClient(app) as c:
        h = _user(c, "level_tester")
        assert _state(c, h)["unlocked_level"] == 1
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": 2}, headers=h).status_code == 403
        assert _session(c, h, 1, good=False)["passed"] is False
        first = _session(c, h, 1, good=True)
        assert first["passed"] is True and _state(c, h)["unlocked_level"] == 1  # one correct session is not enough
        assert _session(c, h, 1, good=True)["action"] == "increase"
        assert _state(c, h)["unlocked_level"] == 2
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": 2}, headers=h).status_code == 201
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": 3}, headers=h).status_code == 403


def test_demo_sessions_may_preview_any_level():
    with TestClient(app) as c:
        h = _user(c, "level_preview")
        assert c.post("/api/sessions", json={"exercise_id": "elbow_flexion", "difficulty": 3, "is_demo": True}, headers=h).status_code == 201
