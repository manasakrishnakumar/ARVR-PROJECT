import numpy as np
from fastapi.testclient import TestClient

from app.exercises.library import get_exercise
from app.main import app
from app.ml.features import FEATURE_NAMES_POSTURE
from app.ml.shadow import ShadowBuffer, parse_landmarks
from app.repetition_detection.counter import Repetition


class Fixed:
    classes_ = np.array([False, True])

    def __init__(self, p):
        self.p = p

    def predict_proba(self, x):
        return np.array([[1 - self.p, self.p]] * len(x))


def bundle(p, exercises=("shoulder_abduction",)):
    return {"model": Fixed(p), "calibrator": ("none", None), "features": FEATURE_NAMES_POSTURE, "exercises": list(exercises)}


def body():
    lm = np.zeros((33, 4))
    for i, (x, y) in {7: (.53, .17), 8: (.47, .17), 11: (.57, .28), 12: (.43, .28), 13: (.59, .44), 14: (.41, .44), 15: (.6, .58), 16: (.4, .58),
                      23: (.55, .58), 24: (.45, .58), 25: (.55, .78), 26: (.45, .78), 27: (.55, .95), 28: (.45, .95), 29: (.55, .97), 30: (.45, .97),
                      31: (.57, .98), 32: (.43, .98), 0: (.5, .16)}.items():
        lm[i] = (x, y, 0, 1)
    return lm.flatten().tolist()


def rep():
    t = [i / 10 for i in range(20)]
    a = [20 + 70 * (1 - abs(i - 10) / 10) for i in range(20)]
    return Repetition(index=1, t_start=0.0, t_end=1.9, peak_progress=1.0, times=t, angles=a, n_frames=20, n_missing=0, reached_target=True)


def ask(p, world=True, exercise="shoulder_abduction"):
    b = ShadowBuffer(get_exercise(exercise), "left", bundle(p))
    for i in range(20):
        b.add(i / 10, body(), body() if world else None)
    return b.opinion(rep())


def test_opinion_follows_probability_and_abstains_in_the_middle():
    assert ask(0.1)["opinion"] == "likely_correct"
    assert ask(0.9)["opinion"] == "likely_incorrect"
    assert ask(0.5)["opinion"] == "unsure"


def test_no_opinion_without_depth_or_for_other_exercises():
    assert ask(0.1, world=False)["opinion"] == "not_available"
    assert ask(0.1, exercise="elbow_flexion")["opinion"] == "not_available"


def test_bad_landmark_messages_are_ignored():
    assert parse_landmarks([1, 2, 3]) is None
    assert parse_landmarks(["a"] * 132) is None
    assert parse_landmarks([float("nan")] * 132) is None
    assert parse_landmarks(body()).shape == (33, 4)


def test_the_opinion_never_changes_counting_and_is_sent_only_when_asked():
    def run(with_landmarks):
        reps, counted = [], 0
        with TestClient(app) as c, c.websocket_connect("/api/ws/analysis?exercise_id=shoulder_abduction&difficulty=1") as ws:
            ws.receive_json()
            for i in range(200):
                t = i / 15
                angle = 20 + 70 * (1 - np.cos(2 * np.pi * t / 4)) / 2
                msg = {"t": t, "angle": float(angle)}
                if with_landmarks:
                    msg |= {"lm": body(), "w": body()}
                ws.send_json(msg)
                while True:
                    r = ws.receive_json()
                    if r["type"] == "state":
                        counted = r["counted_reps"]
                        break
                if i == 199:
                    break
        return counted

    assert run(False) == run(True) >= 2
