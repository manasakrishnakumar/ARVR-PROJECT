"""Model comparison and probability calibration for correct-vs-incorrect repetitions.

Training dataset: REHAB26-ViewAngles (leave-one-participant-out inside it). Test: REHAB24-6 (different people and cameras).
Everything that is chosen (model, calibrator, decision threshold) is chosen from the TRAINING participants only. Caveat: the
test set was already looked at in earlier experiments of this project, so these are not blind results.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from app.ml.dataset import read_csv
from app.ml.external import FEATURE_SETS as COMMON_SETS, _bootstrap_bal_acc, _calibration, _incorrect, _x
from app.ml.features import FEATURE_NAMES_POSTURE

# the full set (head tilt, heel lift, MediaPipe depth cues) needs MediaPipe skeletons on both datasets
FEATURE_SETS = {**COMMON_SETS, "angle_plus_posture_full": FEATURE_NAMES_POSTURE}
UNSURE_BAND = (0.35, 0.65)  # calibrated P(incorrect) inside this band: no opinion

MODELS = {
    "logistic_regression": lambda: make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000)),
    "random_forest": lambda: RandomForestClassifier(n_estimators=200, class_weight="balanced", min_samples_leaf=5, random_state=0),
    "svm_rbf": lambda: make_pipeline(StandardScaler(), SVC(class_weight="balanced", probability=True, random_state=0)),
    "gradient_boosting": lambda: HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, min_samples_leaf=20, class_weight="balanced", random_state=0),
}


def _p(model, x) -> np.ndarray:
    return model.predict_proba(x)[:, list(model.classes_).index(True)]


def out_of_fold(make, rows, feats) -> np.ndarray:
    """P(incorrect) for every training row from a model that did not see that participant."""
    y = np.array(_incorrect(rows))
    out = np.full(len(rows), np.nan)
    for held in sorted({str(r["participant_id"]) for r in rows}):
        tr = [i for i, r in enumerate(rows) if r["participant_id"] != held]
        te = [i for i, r in enumerate(rows) if r["participant_id"] == held]
        m = make().fit(_x([rows[i] for i in tr], feats), y[tr])
        out[te] = _p(m, _x([rows[i] for i in te], feats))
    return out


def fit_calibrator(kind: str, p: np.ndarray, y: np.ndarray):
    if kind == "platt":
        logit = np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4))).reshape(-1, 1)
        return ("platt", LogisticRegression().fit(logit, y))
    if kind == "isotonic":
        return ("isotonic", IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0).fit(p, y))
    return ("none", None)


def calibrate(cal, p: np.ndarray) -> np.ndarray:
    kind, m = cal
    if kind == "platt":
        q = np.clip(p, 1e-4, 1 - 1e-4)
        return m.predict_proba(np.log(q / (1 - q)).reshape(-1, 1))[:, 1]
    if kind == "isotonic":
        return m.predict(p)
    return p


def best_threshold(p: np.ndarray, y: np.ndarray) -> float:
    ts = np.round(np.arange(0.05, 0.96, 0.01), 2)
    scores = [balanced_accuracy_score(y, p >= t) for t in ts]
    best = max(scores)
    return float(min((t for t, s in zip(ts, scores) if s >= best - 1e-9), key=lambda t: abs(t - 0.5)))


def measure(rows, p, thr) -> dict:
    y = np.array(_incorrect(rows))
    pred = p >= thr
    c = _calibration(list(y), p)
    sure = (p < UNSURE_BAND[0]) | (p > UNSURE_BAND[1])
    return {"n": len(rows), "balanced_accuracy": float(balanced_accuracy_score(y, pred)), "macro_f1": float(f1_score(y, pred, average="macro")),
            "roc_auc": float(roc_auc_score(y, p)), "brier": c["brier"], "ece": c["ece"],
            "mean_predicted_incorrect": c["mean_predicted_probability"], "observed_incorrect": c["observed_incorrect_rate"],
            "share_with_an_opinion": float(sure.mean()),
            "balanced_accuracy_when_it_has_an_opinion": float(balanced_accuracy_score(y[sure], pred[sure])) if sure.sum() > 5 and len(set(y[sure])) > 1 else None}


def compare(train, test, sets=FEATURE_SETS) -> dict:
    shared = sorted({str(r["exercise_id"]) for r in train} & {str(r["exercise_id"]) for r in test})
    train = [r for r in train if r["exercise_id"] in shared]
    test = [r for r in test if r["exercise_id"] in shared]
    y = np.array(_incorrect(train))
    results = []
    for fname, feats in sets.items():
        for mname, make in MODELS.items():
            oof = out_of_fold(make, train, feats)
            final = make().fit(_x(train, feats), y)
            raw_test = _p(final, _x(test, feats))
            for cname in ("none", "platt", "isotonic"):
                cal = fit_calibrator(cname, oof, y)
                p_train, p_test = calibrate(cal, oof), calibrate(cal, raw_test)
                thr = best_threshold(p_train, y)
                ext = measure(test, p_test, thr)
                if cname == "none":
                    ext["balanced_accuracy_ci95"] = _bootstrap_bal_acc(test, list(p_test >= thr), 500)
                results.append({"features": fname, "model": mname, "calibration": cname, "threshold": thr,
                                "train_lopo": measure(train, p_train, thr), "external": ext})
    return {"shared_exercises": shared, "n_train": len(train), "n_test": len(test),
            "train_participants": len({r["participant_id"] for r in train}), "test_participants": len({r["participant_id"] for r in test}),
            "results": results}


def select(res: dict) -> dict:
    """Chosen from the training participants only: best leave-one-participant-out balanced accuracy among calibrated candidates,
    ties broken by lower Brier score. The calibrator is the one with the lowest training Brier score."""
    cand = [r for r in res["results"] if r["calibration"] != "none"]
    return max(cand, key=lambda r: (round(r["train_lopo"]["balanced_accuracy"], 3), -r["train_lopo"]["brier"]))


def shadow_choice(res: dict) -> dict:
    """The model used for the experimental live opinion: the Random Forest on the full feature set, the baseline fixed earlier in the
    project (not re-picked from this comparison), with whichever calibrator has the lower Brier score on the TRAINING participants."""
    cand = [r for r in res["results"] if r["model"] == "random_forest" and r["features"] == "angle_plus_posture_full" and r["calibration"] != "none"]
    return min(cand, key=lambda r: r["train_lopo"]["brier"])


def build_shadow_model(train, chosen: dict, shared: list[str], out: Path) -> None:
    train = [r for r in train if r["exercise_id"] in shared]
    feats, make, y = FEATURE_SETS[chosen["features"]], MODELS[chosen["model"]], np.array(_incorrect(train))
    cal = fit_calibrator(chosen["calibration"], out_of_fold(make, train, feats), y)
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": make().fit(_x(train, feats), y), "calibrator": cal, "features": feats, "threshold": chosen["threshold"],
                 "exercises": shared, "name": f"{chosen['model']} / {chosen['features']} / {chosen['calibration']}",
                 "external": chosen["external"]}, out)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    train = read_csv(root / "datasets/external/rehab26/reps.csv")
    out = {}
    for label, f in (("video (MediaPipe skeletons)", "reps_video.csv"), ("motion capture skeletons", "reps.csv")):
        out[label] = compare(train, read_csv(root / "datasets/external/rehab24" / f), FEATURE_SETS if "video" in label else COMMON_SETS)
    main = out["video (MediaPipe skeletons)"]
    chosen = select(main)
    main["selected_by_training_only"] = chosen
    live = shadow_choice(main)
    main["live_shadow_model"] = live
    build_shadow_model(train, live, main["shared_exercises"], root / "artifacts/shadow/model.joblib")
    (root / "docs/results/model-comparison.json").write_text(json.dumps(
        {"kind": "model-comparison", "title": "Model comparison and calibration (train REHAB26, test REHAB24-6)",
         "caveat": "Binary correct/incorrect. All choices made on training participants only; the test set had been looked at in earlier experiments. Few participants, so intervals are wide. Not clinical evidence.",
         "data": out}, indent=1), encoding="utf-8")
    for label, res in out.items():
        print(label, res["n_train"], res["n_test"], res["shared_exercises"])
        for r in res["results"]:
            t, e = r["train_lopo"], r["external"]
            print(f"  {r['features'][:10]:10s} {r['model'][:12]:12s} {r['calibration']:8s} train bAcc {t['balanced_accuracy']:.3f} | test bAcc {e['balanced_accuracy']:.3f} AUC {e['roc_auc']:.3f} Brier {e['brier']:.3f} ECE {e['ece']:.3f} opinion {e['share_with_an_opinion']:.2f}")
    for name, c in (("training-only selection", chosen), ("live shadow model", live)):
        e = c["external"]
        print(name, c["model"], c["features"], c["calibration"], c["threshold"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()})
