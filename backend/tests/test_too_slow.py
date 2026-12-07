import math
import random

from app.exercise_assessment.rules import assess_rep
from app.exercises.library import load_exercises
from app.feature_extraction.features import turns

EX = load_exercises()["elbow_flexion"]


def feats(**kw):
    f = {"rom_deg": 110, "duration_s": 3.0, "peak_velocity_deg_s": 80, "mean_speed_deg_s": 40, "extra_reversals": 0,
         "extra_turns": 0, "peak_progress": 1.0, "reliability": 1.0}
    f.update(kw)
    return f


def test_slow_controlled_repetition_is_correct():
    # a physiotherapy-style slow repetition (about 12 s) with tracking jitter: still correct
    for d in (12.0, 30.0, 55.0):  # people recovering from injury may move very slowly: never wrong for that
        a = assess_rep(EX, 1, feats(duration_s=d, extra_reversals=40, extra_turns=0))
        assert a.label == "acceptable" and "Slow is fine" in a.explanation


def test_very_long_repetition_is_too_slow():
    a = assess_rep(EX, 1, feats(duration_s=75.0))
    assert a.label == "too_slow" and a.score <= 0.5


def test_real_wobble_is_uncontrolled():
    assert assess_rep(EX, 1, feats(duration_s=6.0, extra_turns=4)).label == "uncontrolled"


def test_jitter_is_not_counted_as_direction_change():
    rnd = random.Random(1)
    slow = [160 - 110 * (1 - math.cos(math.pi * i / 90)) / 2 + rnd.uniform(-3, 3) for i in range(181)]  # 12 s out and back at 15 fps
    assert turns(slow) == 1
    wobbly = [160, 120, 130, 100, 112, 60, 75, 55, 160]
    assert turns(wobbly) > 3


def test_coach_says_wrong_when_turning_back_early():
    from app.exercise_assessment.coach import WARN, LiveCoach
    c = LiveCoach(0.8, 1.5)
    lv = None
    for i, p in enumerate([0.1, 0.2, 0.3, 0.4, 0.5, 0.45, 0.35]):  # slow, turns back at half the range
        lv, text = c.cue(i * 0.5, "moving_out", p, True)
    assert lv == WARN and "not far enough" in text
    assert c.cue(5.0, "rest", 0.0, True)[0] != WARN
