"""Live coaching while the person is moving: one short cue per frame from the counter's phase, progress and speed.

It judges only what the angle shows (range reached, speed, whether the joint is visible). Posture cues are added by the
client from the landmarks. Rule-based and illustrative; not a clinical judgement."""
from collections import deque

SPEED_WINDOW_S = 0.4
TOO_FAST_FACTOR = 1.4  # faster than this multiple of the level's minimum repetition time counts as too fast

EARLY_TURN = 0.12  # turning back this far below the furthest point, before the target, is flagged live

GOOD, GO, WARN, UNKNOWN = "good", "go", "warn", "unknown"


class LiveCoach:
    def __init__(self, required_fraction: float, min_rep_duration_s: float):
        self.required = required_fraction
        # one repetition covers the range twice (out and back) in at least min_rep_duration_s
        self.max_speed = TOO_FAST_FACTOR * 2.0 / max(min_rep_duration_s, 0.1)
        self._hist: deque[tuple[float, float]] = deque()
        self._peak = 0.0  # furthest progress in the current movement

    def _speed(self, t: float, progress: float) -> float:
        self._hist.append((t, progress))
        while len(self._hist) > 1 and t - self._hist[0][0] > SPEED_WINDOW_S:
            self._hist.popleft()
        t0, p0 = self._hist[0]
        return abs(progress - p0) / (t - t0) if t - t0 >= SPEED_WINDOW_S * 0.5 else 0.0

    def cue(self, t: float, phase: str, progress: float | None, visible: bool) -> tuple[str, str]:
        """(level, text); level is good (green), go (amber), warn (red) or unknown (grey)."""
        if phase == "calibrating":
            if not visible:
                return UNKNOWN, "I can't see you clearly. Move so the whole joint is in view."
            return GO, "Move through your full comfortable range so I can learn it."
        if not visible or progress is None:
            self._hist.clear()
            return UNKNOWN, "I can't see you clearly. Move so the whole joint is in view."
        if self._speed(t, progress) > self.max_speed:
            return WARN, "Slow down."
        if phase == "target":
            self._peak = 0.0
            return GOOD, "Correct! Hold it."
        if phase == "rest":
            self._peak = 0.0
        if phase == "moving_out":
            self._peak = max(self._peak, progress)
            if self._peak - progress > EARLY_TURN and self._peak < self.required:
                return WARN, "Wrong: not far enough. Go further before coming back."
            return (GO, "Keep going.") if progress < self.required * 0.7 else (GO, "A little further.")
        if phase == "returning":
            return GO, "Good, now return slowly."
        return GO, "Ready. Start the movement."
