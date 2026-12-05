"""Draws the two figures used in docs/ARVR_Project_Report.docx from the project's real result numbers.
Run:  python scripts/make_report_figures.py   (needs matplotlib)"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
NAVY, BLUE, LIGHT = "#1A5376", "#2E74B5", "#EBF5FB"


def box(ax, x, y, w, h, text, fill=LIGHT, edge=NAVY, color="#14202b", size=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fill, ec=edge, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=color, wrap=True)


def arrow(ax, x1, y1, x2, y2, label=None, at=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.4))
    if label:
        lx, ly = at or ((x1 + x2) / 2, (y1 + y2) / 2)
        ax.text(lx, ly, label, fontsize=7.5, color=BLUE, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))


def architecture() -> None:
    fig, ax = plt.subplots(figsize=(9.6, 5.8))
    ax.set_xlim(0, 10.4); ax.set_ylim(-0.1, 6.4); ax.axis("off")
    for x, t in ((1.75, "Unity app (main)"), (5.2, "Web app (companion)"), (8.65, "Backend (local FastAPI)")):
        ax.text(x, 6.15, t, fontsize=10, color=NAVY, weight="bold", ha="center")
    for x in (3.47, 6.93):
        ax.plot([x, x], [0.95, 5.95], ls="--", color="#9aa8b3", lw=1)
    for x, rows in ((0.25, ["Webcam, trainer demo\nor manual slider", "BlazePose in Unity\n(Inference Engine)", "Joint angle +\nlandmark checks", "3D room, AR camera view,\nVR (headset untested)"]),
                    (3.7, ["Webcam or\nsynthetic demo", "MediaPipe pose\nin the browser", "Joint angle +\nlandmark checks", "Live session, AR overlay,\n3D room, plan, dashboard"])):
        for i, t in enumerate(rows):
            box(ax, x, 4.9 - i * 1.15, 3.0, 0.8, t, fill="#ffffff" if i == 3 else LIGHT, size=8.5)
        for i in range(3):
            arrow(ax, x + 1.5, 4.9 - i * 1.15, x + 1.5, 4.55 - i * 1.15)
    for i, t in enumerate(["Smoothing, calibration,\nrepetition state machine", "Rules + live coach\n(optional ML opinion, web)", "SQLite: users, sessions,\nrepetitions", "Adaptive controller,\nlevel locks, reasons"]):
        box(ax, 7.15, 4.9 - i * 1.15, 3.0, 0.8, t, fill="#D9E2F3" if i == 3 else LIGHT, size=8.5)
    for i in range(3):
        arrow(ax, 8.65, 4.9 - i * 1.15, 8.65, 4.55 - i * 1.15)
    arrow(ax, 6.7, 3.0, 7.15, 5.15)
    ax.text(5.2, 0.62, "Both clients send joint angles about 15 times a second over a local WebSocket and receive counts and cues.", fontsize=8, ha="center", color=BLUE)
    ax.text(5.2, 0.12, "No video is sent or stored. Body landmarks leave a client only for the optional ML opinion, the browser-to-Unity relay and research recording.", fontsize=7.8, ha="center", color="#55656f")
    fig.savefig(OUT / "fig-architecture.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def results() -> None:
    d = json.loads((ROOT / "docs/results/external-like-for-like.json").read_text(encoding="utf8"))["data"]
    m = d["methods"]
    angle = m["rf_angle_only (trained on train set)"]["balanced_accuracy"]
    full = m["rf_angle_plus_posture_full (trained on train set)"]["balanced_accuracy"]
    tuned = m["rf_angle_plus_posture_full (threshold chosen on train participants)"]
    inside = d["in_domain_reference_loo_participant"]["rf_angle_plus_posture_full"]["balanced_accuracy"]
    lo, hi = tuned["balanced_accuracy_ci95_participant_bootstrap"]
    labels = ["Angle features\n(other dataset)", "+ posture and depth\n(other dataset)", "+ threshold from\ntraining (other dataset)", "Within test dataset\n(leave one person out)"]
    vals = [angle, full, tuned["balanced_accuracy"], inside]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.bar(labels, vals, color=["#9aa8b3", BLUE, NAVY, "#4a9d7a"], width=0.6)
    ax.axhline(0.5, color="#b42318", ls="--", lw=1.2); ax.text(-0.45, 0.505, "chance = 0.50", color="#b42318", fontsize=8, ha="left")
    ax.errorbar([2], [vals[2]], yerr=[[vals[2] - lo], [hi - vals[2]]], fmt="none", ecolor="black", capsize=5, lw=1.3)
    for i, (bar, v) in enumerate(zip(bars, vals)):
        ax.text(bar.get_x() + bar.get_width() / 2, (hi if i == 2 else v) + 0.012, f"{v:.2f}", ha="center", fontsize=9, weight="bold")
    ax.set_ylim(0.4, max(0.82, inside + 0.07, hi + 0.06)); ax.set_ylabel("Balanced accuracy"); ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelsize=8)
    ax.set_title("Random Forest, correct vs incorrect: trained on REHAB26, tested on REHAB24-6 video", fontsize=10, color=NAVY)
    fig.text(0.5, -0.02, f"Whisker: 95% interval over participants ({lo:.2f} to {hi:.2f}). Source: docs/results/external-like-for-like.json", ha="center", fontsize=7.5, color="#55656f")
    fig.savefig(OUT / "fig-results.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("figure values", [round(v, 3) for v in vals], round(lo, 3), round(hi, 3))


def counting() -> None:
    d = json.loads((ROOT / "docs" / "results" / "counting.json").read_text(encoding="utf8"))
    print("counting.json keys:", list(d)[:8])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    architecture(); results(); counting()
    print("wrote fig-architecture.png and fig-results.png")
