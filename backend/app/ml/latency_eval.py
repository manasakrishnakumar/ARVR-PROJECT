"""Processing time on this computer, per stage, from real recorded video where possible. Not an end-to-end camera measurement:
camera exposure, browser rendering and screen refresh are not included (the web app's "Speed check" measures the browser side
during a real camera session)."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from app.main import app


def stats(v: list[float]) -> dict:
    a = np.array(v)
    return {"n": len(v), "mean_ms": float(a.mean()), "median_ms": float(np.median(a)), "sd_ms": float(a.std()),
            "p95_ms": float(np.percentile(a, 95)), "p99_ms": float(np.percentile(a, 99))}


def pose_times(video: Path, model: Path, frames: int = 300) -> list[float]:
    import cv2

    from app.ml.video_pose import MediaPipeDetector

    cap, det, out, i = cv2.VideoCapture(str(video)), MediaPipeDetector(model), [], 0
    while len(out) < frames:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.cvtColor(cv2.resize(f, (640, 360)), cv2.COLOR_BGR2RGB)
        t0 = time.perf_counter()
        det.detect(f, int(i * 1000 / 30))
        out.append((time.perf_counter() - t0) * 1000)
        i += 1
    det.close()
    return out


def socket_times(with_ml: bool, n: int = 600) -> list[float]:
    from tests.test_shadow import body  # a fixed synthetic skeleton, only to exercise the code path

    out = []
    with TestClient(app) as c, c.websocket_connect("/api/ws/analysis?exercise_id=shoulder_abduction&difficulty=1") as ws:
        ws.receive_json()
        for i in range(n):
            t = i / 15
            msg = {"t": t, "angle": 20 + 70 * (1 - math.cos(2 * math.pi * t / 4)) / 2}
            if with_ml:
                msg |= {"lm": body(), "w": body()}
            t0 = time.perf_counter()
            ws.send_json(msg)
            while ws.receive_json()["type"] != "state":
                pass
            out.append((time.perf_counter() - t0) * 1000)
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    videos = sorted((root / "datasets/external/rehab24/videos/Ex1").glob("*.mp4"))
    res = {}
    for label, name in (("lite (web app)", "pose_landmarker_lite.task"), ("full (dataset processing)", "pose_landmarker_full.task")):
        res[f"pose estimation, MediaPipe Python {label}, 640x360 recorded video, CPU"] = stats(pose_times(videos[0], root / "frontend/public/models" / name))
    res["backend analysis, in-process WebSocket round trip, angle only"] = stats(socket_times(False))
    res["same with experimental ML opinion (body points sent; model run once per repetition)"] = stats(socket_times(True))
    old = root / "docs/results/unity-pose.json"
    res_note = "Unity BlazePose on the CPU averaged about 30 ms per frame in the validation runs (see unity-pose)."
    (root / "docs/results/latency.json").write_text(json.dumps(
        {"kind": "latency", "title": "Processing time per stage (this laptop)",
         "caveat": "Recorded video and in-process measurements on one laptop; not end-to-end camera-to-screen latency. " + res_note, "data": res}, indent=1), encoding="utf-8")
    for k, v in res.items():
        print(f"{k}: median {v['median_ms']:.2f} ms, mean {v['mean_ms']:.2f}, p95 {v['p95_ms']:.2f}, p99 {v['p99_ms']:.2f} (n={v['n']})")
    del old
