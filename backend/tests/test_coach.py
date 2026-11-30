import math

from app.exercise_assessment.coach import LiveCoach
from app.exercises.library import get_exercise, load_exercises
from app.services.analysis import StreamAnalyzer


def test_unseen_joint_is_reported():
    c = LiveCoach(0.6, 1.5)
    assert c.cue(0.0, "rest", None, False)[0] == "unknown"
    assert c.cue(0.1, "moving_out", 0.3, False)[0] == "unknown"


def test_cues_follow_the_phase():
    c = LiveCoach(0.6, 1.5)
    assert c.cue(0.0, "rest", 0.0, True) == ("go", "Ready. Start the movement.")
    assert c.cue(1.0, "moving_out", 0.2, True) == ("go", "Keep going.")
    assert c.cue(2.0, "moving_out", 0.5, True) == ("go", "A little further.")
    assert c.cue(3.0, "target", 0.8, True) == ("good", "Correct! Hold it.")
    assert c.cue(4.0, "returning", 0.4, True)[1] == "Good, now return slowly."


def test_a_jerky_movement_is_told_to_slow_down():
    c = LiveCoach(0.6, 1.5)
    levels = [c.cue(i * 0.1, "moving_out", min(1.0, i * 0.3), True)[0] for i in range(5)]
    assert "warn" in levels


def test_stream_says_correct_at_target_and_never_slow_down_for_a_calm_movement():
    ex = get_exercise("elbow_flexion")
    sa = StreamAnalyzer(ex, 1)
    seen = []
    for i in range(15 * 12):
        t = i / 15
        p = (1 - math.cos(2 * math.pi * t / 4)) / 2
        seen.append(sa.push(t, ex.start_angle_deg + p * (ex.target_angle_deg - ex.start_angle_deg)).coach_level)
    assert "good" in seen and "warn" not in seen
    assert sa.push(13.0, None).coach_level == "unknown"


def test_posture_limits_and_cautions_are_defined_where_expected():
    ex = load_exercises()
    assert ex["elbow_flexion"].upright_torso_max_deg == 20
    for bent in ("squat", "lunge", "push_up", "sit_to_stand", "knee_extension_seated"):
        assert ex[bent].upright_torso_max_deg is None
    assert "inaccurate" in ex["push_up"].caution
