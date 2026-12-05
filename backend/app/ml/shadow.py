"""Experimental machine-learning second opinion shown beside the rule-based feedback ("shadow mode").

It never changes counting, labels, scores or difficulty. The model is the calibrated Random Forest built by
`app.ml.model_compare` from REHAB26 (local file, not shipped: the dataset licence is non-commercial). Measured on a different
dataset (REHAB24-6 videos) its balanced accuracy was about 0.69, so it abstains whenever it is unsure.
The client sends body landmarks to the local backend only when the person switches this on; they are not stored.
"""
from collections import deque
from functools import lru_cache
from pathlib import Path

import numpy as np

from app.core.config import settings
from app.exercises.library import Exercise
from app.feature_extraction.features import rep_features
from app.feature_extraction.posture import posture_features
from app.ml.features import FEATURE_NAMES_POSTURE, ml_features
from app.ml.model_compare import UNSURE_BAND, calibrate
from app.repetition_detection.counter import Repetition

MAX_FRAMES = 900  # about a minute at 15 per second
MIN_FRAMES = 5
NOTE = "Experimental research model (about 69% balanced accuracy on new data). The rules decide; this is only a second opinion."


@lru_cache
def load_bundle(path: str | None = None) -> dict | None:
    import joblib

    p = Path(path) if path else settings.artifacts_dir / "shadow" / "model.joblib"
    return joblib.load(p) if p.exists() else None


def parse_landmarks(flat) -> np.ndarray | None:
    """132 numbers (33 x [x, y, z, visibility]) to an array, or None if the message is not exactly that."""
    if not isinstance(flat, list) or len(flat) != 132:
        return None
    try:
        a = np.array(flat, dtype=float)
    except (TypeError, ValueError):
        return None
    return a.reshape(33, 4) if np.isfinite(a).all() and np.abs(a).max() < 100 else None


def _answer(opinion: str, text: str, p: float | None = None) -> dict:
    return {"opinion": opinion, "text": text, "p_incorrect": None if p is None else round(p, 2), "note": NOTE}


class ShadowBuffer:
    def __init__(self, ex: Exercise, side: str, bundle: dict | None = None):
        self.ex, self.side = ex, "RIGHT" if side.lower() == "right" else "LEFT"
        self.bundle = bundle if bundle is not None else load_bundle()
        self.frames: deque[tuple[float, np.ndarray, np.ndarray | None]] = deque(maxlen=MAX_FRAMES)

    def add(self, t: float, lm, world) -> None:
        a = parse_landmarks(lm)
        if a is not None:
            self.frames.append((t, a, parse_landmarks(world)))

    def opinion(self, rep: Repetition) -> dict:
        b = self.bundle
        if b is None:
            return _answer("not_available", "ML opinion unavailable: the model has not been built on this computer.")
        if self.ex.id not in b["exercises"]:
            return _answer("not_available", "ML opinion covers only: " + ", ".join(x.replace("_", " ") for x in b["exercises"]) + ".")
        inside = [(a, w) for t, a, w in self.frames if rep.t_start - 1e-6 <= t <= rep.t_end + 1e-6]
        if len(inside) < MIN_FRAMES or any(w is None for _, w in inside):
            return _answer("not_available", "ML opinion needs the camera's body points for this repetition.")
        posture = posture_features(np.stack([a for a, _ in inside]), np.stack([w for _, w in inside]), self.ex, self.side)
        raw = {**rep_features(rep), **posture}
        if raw["reliability"] < 0.7 or posture["posture_reliability"] < 0.5:
            return _answer("unsure", "ML opinion: unsure (tracking was not reliable enough).")
        full = ml_features(raw, self.ex, posture=True)
        x = [[full[FEATURE_NAMES_POSTURE.index(n)] for n in b["features"]]]
        proba = b["model"].predict_proba(x)[:, list(b["model"].classes_).index(True)]
        p = float(calibrate(b["calibrator"], proba)[0])
        if p < UNSURE_BAND[0]:
            return _answer("likely_correct", "ML opinion: likely correct.", p)
        if p > UNSURE_BAND[1]:
            return _answer("likely_incorrect", "ML opinion: possibly incorrect.", p)
        return _answer("unsure", "ML opinion: unsure.", p)
