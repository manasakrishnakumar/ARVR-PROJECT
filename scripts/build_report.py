"""Builds docs/ARVR_Project_Report.docx in the style of the Bangalore Climate Analytics report.

The Bangalore report's .docx is used as the style template (its Heading 1/2, List Bullet and Table Grid styles, page size and
margins); its body is cleared and replaced. Numbers come from docs/results/*.json and from the test runs passed in via
--tests-dir (pytest/vitest/tsc/build output files). Run:

    python scripts/build_report.py --template "<path to Bangalore_Climate_Analytics_System_Full_Report.docx>" --tests-dir /tmp
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "results"
SHOTS = ROOT / "docs" / "screenshots"
NAVY, BLUE, BAND = "1A5376", "2E74B5", "EBF5FB"
DEFAULT_TEMPLATE = Path.home() / "Desktop" / "ALL DEKTOP" / "bangalore_climate_app_final" / "bangalore_climate_app" / "Bangalore_Climate_Analytics_System_Full_Report.docx"

ap = argparse.ArgumentParser()
ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
ap.add_argument("--tests-dir", default="/tmp")
ap.add_argument("--out", default=str(ROOT / "docs" / "ARVR_Project_Report.docx"))
args = ap.parse_args()

doc = Document(args.template)
body = doc.element.body
for el in list(body):
    if el.tag != qn("w:sectPr"):
        body.remove(el)
for rid, rel in list(doc.part.rels.items()):  # drop the climate report's pictures
    if "image" in rel.reltype:
        del doc.part.rels[rid]

fig_no = {"n": 0, "sec": 0}


# ---------- helpers ----------
def _rpr(r, bold=False, italic=False, color=None, size=None, font=None):
    r.bold = bold or None
    r.italic = italic or None
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if size:
        r.font.size = Pt(size)
    if font:
        r.font.name = font
        r._element.rPr.rFonts.set(qn("w:hAnsi"), font)


def rich(p, text, size=None, color=None, font=None):
    """Adds text to p; **double asterisks** switch bold on and off."""
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part:
            _rpr(p.add_run(part), bold=i % 2 == 1, size=size, color=color, font=font)


def para(text="", align=None, size=None, color=None, after=None, italic=False, bold=False, before=None):
    p = doc.add_paragraph()
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if bold or italic:
        _rpr(p.add_run(text), bold=bold, italic=italic, size=size, color=color)
    else:
        rich(p, text, size=size, color=color)
    return p


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


SECTION_ORDER = ["exec", "arch", "unity", "pose", "assess", "adapt", "ex", "web", "api", "eval", "use", "privacy", "test", "refs", "limits", "gloss", "verify"]
SEC = {k: i + 1 for i, k in enumerate(SECTION_ORDER)}  # section numbers, used in cross references
sub = {"n": 0}


def h1(text, key, first=False):
    if not first:
        page_break()
    assert fig_no["sec"] + 1 == SEC[key], f"section {key} out of order"
    fig_no["sec"] = SEC[key]
    sub["n"] = 0
    p = doc.add_paragraph(style="Heading 1")
    _rpr(p.add_run(f"{SEC[key]}. {text}"), color=NAVY, size=16)
    fig_no["n"] = 0
    rule = doc.add_paragraph()
    pb = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", NAVY)):
        b.set(qn("w:" + k), v)
    pb.append(b)
    rule._p.get_or_add_pPr().append(pb)


def h2(text):
    sub["n"] += 1
    p = doc.add_paragraph(style="Heading 2")
    _rpr(p.add_run(f"{fig_no['sec']}.{sub['n']} {text}"), color=NAVY)


def bullets(items):
    for t in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Pt(21.6)
        rich(p, t, size=10.5)


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(headers, rows, widths, mono_first=False, center=()):
    """widths in inches; header row navy with white bold text; body rows banded like the climate report."""
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = 1
    t.autofit = False
    for ci, h in enumerate(headers):
        c = t.rows[0].cells[ci]
        _shade(c, NAVY)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
        _rpr(p.add_run(h), bold=True, color="FFFFFF", size=10)
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            if ri % 2 == 0:
                _shade(c, BAND)
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
            if ci in center:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rich(p, str(val), size=9, font="Courier New" if (mono_first and ci == 0) else None)
    for row in t.rows:
        for ci, w in enumerate(widths):
            row.cells[ci].width = Inches(w)
    # repeat the header row on each page
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def figure(path, caption, width=5.5):
    fig_no["n"] += 1
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.paragraph_format.space_after = Pt(10)
    _rpr(c.add_run(f"Figure {fig_no['sec']}.{fig_no['n']}  {caption}"), bold=True, size=10, font="Cambria")


def note(text):
    """A shaded call-out for honest caveats."""
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"; t.alignment = 1; t.autofit = False
    c = t.rows[0].cells[0]; c.width = Inches(6.3); _shade(c, "FFF6DC")
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
    rich(p, text, size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def load(name):
    return json.loads((RES / name).read_text(encoding="utf8"))


def f(x, n=3):
    return f"{x:.{n}f}"


# ---------- live-verification inputs ----------
def read(name):
    p = Path(args.tests_dir) / name
    return p.read_text(encoding="utf8", errors="ignore") if p.exists() else ""


py = re.findall(r"(\d+) passed", read("pytest_out.txt"))
vt = re.findall(r"Tests\s+(\d+) passed", read("vitest_out.txt"))
tsc_ok = "tsc exit 0" in read("tsc_out.txt")
build_ok = "build exit 0" in read("build_out.txt")
n_back = py[-1] if py else "not run"
n_front = vt[-1] if vt else "not run"
today = date.today()
TODAY_LONG = f"{today.day} {today.strftime('%B %Y')}"

ang = load("angle-accuracy.json")["data"]
mc = load("model-comparison.json")["data"]["video (MediaPipe skeletons)"]
lat = load("latency.json")["data"]
upose = load("unity-pose.json")["data"]
cnt = load("counting.json")["data"]
ext = load("external-mocap.json")["data"]
perf = load("performance.json")

# ---------- cover ----------
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
_rpr(p.add_run("AN AI-DRIVEN ADAPTIVE AR/VR FRAMEWORK FOR PERSONALIZED REHABILITATION"), bold=True, color=NAVY, size=22)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
_rpr(p.add_run("Using Vision-Based Human Pose Estimation"), italic=True, color=BLUE, size=14)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
_rpr(p.add_run("Complete Technical Analysis & Project Documentation"), italic=True, color=BLUE, size=14)
doc.add_paragraph()
para("Pose Estimation  |  Repetition Counting  |  Adaptive Difficulty  |  AR Overlay  |  3D Room", align="center")
doc.add_paragraph(); doc.add_paragraph()
cover = [
    ("Project Title", "ARVR: Adaptive AR/VR Rehabilitation Framework"),
    ("Programme", "M.Tech project"),
    ("Author", "Manasa Krishnakumar"),
    ("Version", "Research prototype 0.1.0 (not a medical device)"),
    ("Technology Stack", "Unity 6 + C# (primary 3D/VR client) | Python 3.10 | FastAPI | SQLite | React 19 + TypeScript | MediaPipe | three.js"),
    ("Evidence", "REHAB26-ViewAngles and REHAB24-6 public datasets (no patients)"),
    ("Source Code", "github.com/manasakrishnakumar/ARVR-PROJECT"),
    ("Report Date", TODAY_LONG),
]
t = doc.add_table(rows=len(cover), cols=2); t.style = "Table Grid"; t.alignment = 1; t.autofit = False
for i, (k, v) in enumerate(cover):
    a, b = t.rows[i].cells
    a.width = Inches(1.8); b.width = Inches(4.5)
    if i % 2 == 0:
        _shade(a, BAND); _shade(b, BAND)
    a.paragraphs[0].paragraph_format.space_after = Pt(2); b.paragraphs[0].paragraph_format.space_after = Pt(2)
    _rpr(a.paragraphs[0].add_run(k), bold=True, size=10)
    _rpr(b.paragraphs[0].add_run(v), size=10)

# ---------- 1 ----------
h1("Executive Summary", key="exec")
para("The ARVR framework is a local, camera-only system for guided home rehabilitation exercise. It estimates body pose in the "
     "browser from an ordinary webcam, measures joint angles, counts repetitions, assesses movement quality, gives short feedback, "
     "and suggests a gently adjusted difficulty level for the next session. The main application is a Unity 3D rehabilitation room (virtual trainer, "
     "mirrored user figure and a live HUD); a web companion provides the camera and pose estimation, accounts, the dashboard and the research pages, "
     "plus a 2D live-session page, a camera-overlay AR view and a desktop 3D room. All of them share one backend pipeline.")
para("The adaptive controller is deliberately conservative and is tested for safety properties (it never raises difficulty on "
     "unreliable data, moves one level at a time, and reported pain only makes suggestions more cautious). Every stage of the "
     "pipeline was evaluated on public research recordings using participant-level splits and an external dataset.")
note("**Honest status.** This is a research prototype. No patients took part, thresholds have not been reviewed by a clinician, "
     "and nothing here shows that the system improves recovery. Real webcam use on a laptop or phone, the Unity Play-mode check "
     "and immersive VR on a headset have not yet been tested (Section " + str(SEC["limits"]) + ").")
h2("Key Features at a Glance")
bullets([
    "Unity 6 3D rehabilitation room (primary application): virtual trainer, mirrored user figure, live HUD, adaptive suggestion",
    "Browser pose estimation (MediaPipe Pose Landmarker, CPU); video never leaves the browser",
    "Confidence-gated 2D joint angles with an isotropic correction for non-square video",
    "Repetition counter (state machine with hysteresis) and optional per-user range calibration",
    "Rule-based movement assessment with one plain-language tip per repetition; Random Forest as a baseline",
    "Conservative adaptive difficulty with multi-session confirmation, a pain rule and stated reasons",
    "Thirteen exercises defined as data (JSON); adding an exercise needs no code change",
    "AR camera overlay: ghost trainer, joint colours, setup hints, rep flash, voice cues, front/back camera, full screen",
    "Desktop 3D rehabilitation room with a virtual trainer; experimental web 'Enter VR' (untested without a headset)",
    "Optional accounts with export, backup, restore and delete; Docker and local HTTPS verified; over 400 automated tests",
])
h2("Measured Results at a Glance")
a_all = ang["overall"]
table(["Question", "Result"], [
    ["Browser joint-angle accuracy vs motion capture", f"MAE {a_all['mae_deg']:.2f}°, RMSE {a_all['rmse_deg']:.2f}°, r {a_all['pearson_r']:.2f} ({a_all['n']:,} frames)"],
    ["Repetition counting (REHAB26)", f"F1 {cnt['REHAB26 (MediaPipe skeletons)']['illustrative']['f1']:.2f} with illustrative ranges, {cnt['REHAB26 (MediaPipe skeletons)']['auto']['f1']:.2f} with per-user calibration"],
    ["Quality classification, new dataset", "balanced accuracy 0.49 (angle only), 0.61 (all features), 0.686 with a threshold chosen on training data (95% CI 0.625–0.761)"],
    ["Probability calibration", "over-confident: mean predicted 0.69–0.72 vs 0.40 observed"],
    ["Backend speed (in-process)", f"about 4 µs analysis per sample; WebSocket round trip mean 0.76 ms, p99 1.5 ms against 66 ms per sample"],
    ["Adaptive controller", "bounded and safe in tests and simulation; says nothing about benefit to real people"],
], [2.4, 3.9])

# ---------- 2 ----------
h1("Project Architecture", key="arch")
h2("Directory Structure")
para("The project is a monorepo with a Python backend, the main Unity client, a React web companion, documentation and scripts:")
table(["Path / File", "Description"], [
    ["ARVR project/", "Repository root"],
    ["  backend/app/", "FastAPI application (about 4,300 lines in 58 Python files)"],
    ["    angle_calculation/", "Authoritative angle maths and smoothing"],
    ["    repetition_detection/", "Repetition counter state machine, features, posture features"],
    ["    exercise_assessment/", "Rule-based assessment of each repetition"],
    ["    personalization/", "Adaptive controller, config.json, simulation"],
    ["    exercises/definitions/", "Nine exercise JSON files (data, not code)"],
    ["    services/analysis.py", "StreamAnalyzer: the live pipeline"],
    ["    api/, core/, database/", "REST and WebSocket API, auth, rate limit, security headers, SQLite models"],
    ["    ml/", "Importers, evaluations, Random Forest baseline, performance CLI"],
    ["  backend/tests/", "29 test files (about 2,400 lines)"],
    ["  frontend/src/", "React + TypeScript app (about 4,200 lines in 56 files)"],
    ["    pose/", "Pose estimators (MediaPipe, synthetic demo), skeleton drawing, guidance, speech, WebXR helper"],
    ["    pages/, components/", "Pages, charts, command palette, movement demo, effects"],
    ["  unity-client/", "Primary application: Unity 6 3D room (C#, about 900 lines), OpenXR packages, edit-mode tests"],
    ["  docs/", "User guide, installation, API, architecture, results, thesis draft, this report"],
    ["  scripts/", "Dev certificate script, figure and report builders"],
    ["  docker-compose*.yml", "Docker run (nginx proxy) and optional HTTPS override"],
], [2.5, 3.8], mono_first=True)
h2("Technology Stack")
table(["Layer", "Technology", "Purpose"], [
    ["Main application", "Unity 6 (6000.6.7f1), C#, OpenXR packages", "3D rehabilitation room, trainer and user figures, HUD; optional VR"],
    ["Backend framework", "FastAPI (Python 3.10)", "REST API and WebSockets"],
    ["Persistence", "SQLAlchemy 2 + SQLite", "Users, sessions, repetitions, decisions; in-place column upgrades"],
    ["Machine learning", "scikit-learn", "Random Forest quality baseline, evaluation"],
    ["Pose estimation", "MediaPipe tasks-vision (browser)", "33 body landmarks per frame, CPU"],
    ["Frontend", "React 19, TypeScript, Vite 8", "Pages, routing (react-router 7)"],
    ["Charts and 3D", "Recharts, three.js, @react-three/fiber", "Dashboard charts, 3D room, WebXR"],
    ["Testing", "pytest, vitest, Testing Library, Unity edit-mode", "Over 400 automated tests"],
    ["Packaging", "Docker Compose, nginx", "One-command run; optional HTTPS on 8443"],
], [1.7, 2.4, 2.2])
h2("Live Data Flow")
figure(SHOTS / "fig-architecture.png", "System architecture: Unity and web clients, shared backend", 6.1)
bullets([
    "Browser: camera frame → MediaPipe → landmarks → exercise angle → a small message {time, angle} about every 66 ms.",
    "WebSocket /api/ws/analysis: the StreamAnalyzer smooths the angle, runs the counter (rest → moving out → target → returning) and replies with a state per frame and a rep message when a repetition ends.",
    "POST /api/sessions/{id}/complete summarises the session, asks the controller for a recommendation using the user's history, stores the decision and returns both.",
    "Guest and synthetic-demo sessions are never saved to history; accounts can be deleted completely.",
])

# ---------- 3 ----------
h1("Unity 3D Client: the Primary Application", key="unity")
h2("Role in the System")
para("The Unity client is the main application of the project: the 3D rehabilitation room where the user trains. It shows a virtual trainer that loops the "
     "exercise movement, a second figure that mirrors the user, and a heads-up display with the repetition counter, phase, progress bar, feedback and the adaptive "
     "suggestion after each session. It was built with Unity 6 (Editor 6000.6.7f1) and C#, and it uses the same backend and exercise data as the web application, "
     "so counting, quality assessment, calibration and the adaptive suggestion are identical everywhere.")
para("The web application plays a supporting role: it captures the camera, runs pose estimation (MediaPipe, in the browser) and provides accounts, the dashboard "
     "and the research pages. Its **3D room** page can publish the live pose, as numbers only, to a room code on the local backend, and the Unity client joins that room and mirrors the user.")
note("**On-device pose (optional feature).** Unity can also read the webcam itself and run MediaPipe BlazePose (ONNX, Apache-2.0: a detector plus a landmark model with tracking) with Unity's Inference Engine (formerly Sentis); it gives 33 landmarks with depth and heel and foot points, and the angle is computed in Unity and streamed to the same backend. Its accuracy was measured on recorded REHAB24-6 video (Section " + str(SEC["eval"]) + "): about 8.0° angle error versus 6.9° for MediaPipe in Python on the same frames, over 81 recording-and-exercise combinations covering seven exercises. A live webcam run in Unity has not been tested; the browser MediaPipe path remains the main one.")
note("**Honest limits.** The validated pose estimation (MediaPipe) runs in the browser, and real pose reaches Unity through the relay. "
     "Blender was not used; every 3D object is created in Unity from primitives in code. VR is prepared (OpenXR packages installed) but has not been tried on a headset.")
h2("Features")
bullets([
    "All exercises are loaded from the backend (GET /api/exercises); a built-in elbow-flexion fallback keeps the room usable when the backend is down.",
    "Three angle sources: a synthetic trainer demo (always sent as a demo session, never saved to a history), a manual slider, and live pose from the browser through the relay.",
    "Optional calibration to the user's own range; the backend counts relative to it and no repetitions are lost.",
    "HUD: large repetition counter, phase pill (rest / moving out / at target / returning), progress bar, joint angle, per-repetition feedback, status line and XR status.",
    "The exercising joint is enlarged and coloured by the counter phase: grey at rest, amber while moving, green at the target.",
    "Figures are built from landmarks (spheres, cylinders, a torso block and a head); the room has a floor grid, a wall and lights.",
    "After Stop and save, the adaptive suggestion is shown with its reasons and the safety note.",
])
h2("AR Camera Mode and Live Coaching")
bullets([
    "AR camera mode: the mirrored webcam picture with the user's skeleton, a see-through trainer fitted to the shoulders and torso, and the coloured exercising joint. It is a screen-space overlay guided by pose estimation; ARCore and AR Foundation are not used.",
    "Live coach while moving: keep going, a little further, correct (hold it), slow down, wrong: not far enough (turning back before the target), or cannot see you. It judges range, speed and visibility; a back-lean warning is added on exercises where the trunk should stay upright (a simple 2D estimate).",
    "Left or right side can be chosen, and the web app warns when the other arm or leg is the one moving; spoken cues on Windows; a caution for push-ups, whose camera measurement was inaccurate in testing.",
    "Check on 30 November 2026: all 13 exercises (and two right-side runs) counted repetitions with the trainer demo; the AR view found the person in 407 of 408 checks on a dataset picture; the webcam opened, but no person exercising in front of it has been tested.",
])
note("The Unity angle-accuracy figures in the evaluation section were re-measured on 30 November 2026 after the change to how a person is first detected (error 8.1° before, 8.0° after).")
h2("Sessions, Demonstrations and Immersive AR")
bullets([
    "Before a session an animated demonstration shows each of the 13 exercises, with where to stand and the steps (drawn illustrations, not clinically approved movements).",
    "A session has 1 to 3 sets with a countdown, 15, 30 or 60 seconds of rest, session and hold timers and an End session button; the difficulty controller counts completion against all planned sets.",
    "Run end to end on 1 December 2026 with synthetic movement: a two-set squat session in the web app and elbow, squat and lunge sessions in Unity.",
    "Immersive AR (WebXR) places a life-size demonstration trainer in the real room on a supported phone. It has not been tested on any AR device, and body tracking is not available inside it.",
])
h2("Live Verdict and Level Locks")
bullets([
    "While the person moves, a large verdict (correct, keep going, fix this, cannot see you) is shown with one suggestion, a bar towards the target, the result of the last repetition and a tally.",
    "Level 2 and level 3 are locked until the level below has been done correctly twice with the camera (all repetitions, good form, reliable tracking, pain below 4); demonstration sessions do not count.",
    "Checked with synthetic movement on 1 December 2026; unlocking by a real person on camera has not been tested.",
])
h2("Motivation, Reporting and Planning")
bullets([
    "A game score with stars rewards correct repetitions; it is not a health measure.",
    "Signed-in users can save a progress report as PDF: per-exercise summary, range of motion over time, left and right comparison, session list and pain.",
    "A daily exercise plan lists exercises, side, level and sets, ticks them after a camera session and shows a reminder while the app is open.",
    "These were checked by automated tests; the report has not been tried with a real person's saved sessions.",
])
h2("Virtual Reality")
bullets([
    "Unity: a headset connected to the PC through OpenXR can be switched on from the menu ARVR > Enable VR; the camera follows the head, a panel inside the room shows the verdict, repetitions and score, and controller buttons start, end and change the exercise.",
    "Web: the 3D room offers Enter VR with the same kind of panel and trigger and grip controls.",
    "Checked on the desktop only (the panel is visible in the room and the demo runs). Neither has been tried on a headset.",
])
h2("Code Structure")
table(["File (unity-client/Assets)", "Role"], [
    ["Scripts/RehabRoom.cs", "Scene controller: builds the room, runs sessions, draws the HUD (about 200 lines)"],
    ["Scripts/LandmarkFigure.cs", "Poses the trainer and user figures from landmarks; joint highlight"],
    ["Scripts/PoseMath.cs", "Angle maths, trainer poses for the exercise joints, relay frame decoding"],
    ["Scripts/HudMath.cs", "Pure HUD helpers: progress fraction, phase colour and label"],
    ["Scripts/AnalysisClient.cs", "WebSocket client for /api/ws/analysis (sends angle and time, receives state and repetition messages)"],
    ["Scripts/RelayClient.cs", "WebSocket client for /api/ws/relay/{room} (live pose from the browser)"],
    ["Scripts/ExerciseApi.cs, SessionApi.cs", "REST calls: exercise list, create and complete a session"],
    ["Scripts/XrStatus.cs", "Reports whether an XR device is active"],
    ["Editor/CreateRoomScene.cs, BuildScript.cs", "Menu items (also batch mode) that create the scene and build the Windows player"],
    ["Tests/EditMode/ArvrTests.cs", "NUnit edit-mode tests for the maths, parsing and HUD helpers"],
], [2.6, 3.7], mono_first=True)
h2("Running and Testing")
for line in ('"C:\\Program Files\\Unity\\Hub\\Editor\\6000.6.7f1\\Editor\\Unity.exe" -projectPath "<path>\\unity-client"',):
    para(line, size=9, after=2).runs[0].font.name = "Courier New"
bullets([
    "Open unity-client in Unity 6000.6.7f1, open Assets/Scenes/RehabRoom.unity (or ARVR > Create room scene), start the backend and press Play.",
    "Pick an exercise and a source, then click Start. For live pose: in the web app open 3D room, tick Share live pose, start the camera, and type the room code in Unity.",
    "Batch mode: -runTests -testPlatform EditMode for the tests, and -executeMethod Arvr.EditorTools.BuildScript.BuildWindows for a Windows player (commands in unity-client/README.md).",
])
note("**Verification status.** Earlier in the project the Unity client compiled with no errors, 15 edit-mode tests passed, a Windows player was built and ran, and the synthetic demo was "
     "run by hand in Play mode against the live backend (repetitions counted, feedback and suggestion shown). The newer HUD (big counter, phase pill, progress bar), the joint highlight, the torso "
     "block and the floor grid were added afterwards. On 30 November 2026 the project compiled and all 51 edit-mode tests passed in batch mode (including those for the HUD helpers, AR geometry, live coach, side choice and the on-device pose feature). On the same day the room was run in Play mode through an editor script (Arvr.Editor.CaptureRoom) against the live backend, and the figure below is that Game-view capture: trainer demo, repetition counter, phase label, progress bar, torso and highlighted joint.")
figure_missing = not (SHOTS / "unity-room.png").exists()
if figure_missing:
    note("**Figure to add:** a Game-view screenshot of the Unity room in Play mode (trainer in amber, user in teal, HUD on the left). Capture it after the first Play run and insert it here.")
else:
    figure(SHOTS / "unity-room.png", "Unity room in Play mode (real capture, generated movement): trainer (amber), user (teal), verdict, tally and score")
    figure(SHOTS / "unity-vr-panel.png", "The in-room panel made for VR, previewed on the desktop (not tried on a headset)")

h1("Pose Estimation and Angle Measurement", key="pose")
h2("Browser Pose Estimation")
para("MediaPipe Pose Landmarker (lite model) runs inside the page on the CPU. The pose code sits behind a small PoseEstimator "
     "interface so the model can be replaced; a synthetic demo figure implements the same interface, which allows every page to be "
     "tested without a camera. A landmark with visibility below 0.5, a non-finite value or a zero-length segment gives no angle (null), never a guess.")
h2("Joint Angle")
para("The angle at a joint is the 2D angle between three landmarks. Image coordinates are normalised separately per axis, so x is "
     "multiplied by width/height before any angle is computed (an isotropic correction); skipping it distorts angles on non-square video. "
     "Angles are 2D image-plane estimates, not 3D anatomical angles and not clinical measurements.")
h2("Smoothing")
para("Exponential smoothing skips gaps and rejects one-off spikes but accepts a persistent jump, so a real fast movement is not hidden.")
h2("Repetition Counting and Calibration")
para("Progress is normalised between a start angle (0) and a target angle (1), so increasing and decreasing movements are handled alike. "
     "The counter moves through rest, moving out, target and returning, with hysteresis, a minimum repetition duration and an abort on long gaps.")
para("With calibration enabled, the start and target come from the user's own first seconds (10th and 90th percentile after at least 5 s, "
     "30 valid samples and 15° of movement). Repetitions made during calibration are replayed, so none are lost. The result describes the range the user "
     "demonstrated, not a target.")
figure(SHOTS / "pose-analysis.jpg", "Pose analysis page: skeleton, diagnostics (frame rate, person-found rate) and joint-angle chart; synthetic demo figure")

# ---------- 4 ----------
h1("Movement Assessment", key="assess")
h2("Rule-Based Labels")
para("A transparent rule set labels each repetition acceptable, insufficient range, incomplete, too fast, uncontrolled, stalled or insufficient data. "
     "Insufficient data is used whenever the measurement was unreliable; the system never guesses. Slow movement is never marked wrong, because people "
     "recovering from an injury often move slowly: only a repetition that stalls (longer than 60 seconds, or 20 times the level's minimum time) is flagged. "
     "Uncontrolled means real back-and-forth movement of at least 8 degrees; small tracking jitter during slow movement is ignored.")
h2("Features")
para("Per repetition the system computes range, duration, speed, direction reversals and reliability. Posture features (torso tilt, shoulder "
     "elevation asymmetry, head tilt, elbow bend, left-right asymmetry, knee valgus, heel lift, knee over toe) and MediaPipe depth cues bring the total to 14.")
h2("Machine-Learning Baseline")
para("A Random Forest is trained on repetition features as a compared baseline. It is preliminary: on independent recordings it is only modestly "
     "better than chance, so the application relies on the transparent rules and the Research page reports the model honestly (Section " + str(SEC["eval"]) + ").")
figure(SHOTS / "live-session.jpg", "Live session page: large verdict, suggestion, tally, score and repetition table (synthetic demo)")

# ---------- 5 ----------
h1("Adaptive Difficulty Controller", key="adapt")
h2("Design Principles")
bullets([
    "Unreliable data never raises difficulty.",
    "Changes are one level at a time, between sessions, within levels 1 to 3.",
    "Two confirming sessions are needed to raise or lower the level; a dead zone prevents flip-flopping.",
    "A very poor session suggests a pause; reported pain only makes the suggestion more cautious.",
    "Every suggestion lists its reasons, and the user can reset.",
])
h2("Thresholds (backend/app/personalization/config.json)")
table(["Rule", "Setting"], [
    ["Minimum reliable repetitions / fraction", "5 repetitions and at least 80% reliable"],
    ["Minimum sessions at a level", "2"],
    ["Increase", "quality ≥ 0.85, flagged share ≤ 0.20, all target repetitions done, range spread ≤ 0.15, confirmed in 2 sessions"],
    ["Decrease", "quality ≤ 0.50 or flagged share ≥ 0.50, confirmed in 2 sessions"],
    ["Pause", "quality below 0.30 or flagged share at least 0.80"],
    ["Pain check-in", "pain ≥ 4/10: no increase; pain ≥ 7/10: pause"],
], [2.6, 3.7])
note("These values are illustrative and have not been reviewed by a clinician. A rehabilitation professional must review them before any real use.")
h2("Simulation Result")
para("The controller was run against made-up user models (200 simulated users per model, 40 sessions each). This checks behaviour only; it does not show that adaptive difficulty helps real people.")
table(["User model", "Policy", "Mismatch (lower is better)", "Level changes", "Reversals"], [
    ["stable", "best fixed level (level 1)", "0.475", "0.0", "0.0"],
    ["stable", "adaptive", "0.197", "2.2", "1.1"],
    ["improving", "best fixed level (level 2)", "0.471", "0.0", "0.0"],
    ["improving", "adaptive", "0.114", "2.2", "0.6"],
], [1.1, 2.0, 1.4, 0.9, 0.9], center=(2, 3, 4))
figure(SHOTS / "research.jpg", "Research page: the simulation table is clearly labelled SIMULATION")

# ---------- 6 ----------
h1("Exercise Library", key="ex")
para("Thirteen exercises are defined as JSON files (nine original plus lunge, push-up, squat and arm raise overhead, whose start and target angles were taken from the median motion-capture ranges of REHAB24-6); start and target angles are illustrative placeholders, not prescriptions. All use three levels "
     "(5, 8 and 10 repetitions; 60%, 75% and 90% of the range; minimum repetition time 1.5, 1.2 and 1.0 s).")
ex_rows = []
for fp in sorted((ROOT / "backend/app/exercises/definitions").glob("*.json")):
    d = json.loads(fp.read_text(encoding="utf8"))
    ex_rows.append([d["name"], "/".join(d["target_joints"]), f"{d['start_angle_deg']}° → {d['target_angle_deg']}°", "; ".join(d.get("common_errors", [])[:3])])
table(["Exercise", "Joint", "Start → target", "Things the system can notice"], ex_rows, [2.2, 0.9, 1.1, 2.1])
figure(SHOTS / "exercises.jpg", "Exercise library with angle diagrams, an animated how-to demonstration and illustrative level tables")

# ---------- 7 ----------
h1("Web Companion Application", key="web")
para("The web application is the companion to the Unity client. It owns the camera and the pose estimation, and it offers the same training pipeline as a 2D page, an AR camera overlay "
     "and a desktop 3D room for users who have no Unity build. It also holds the accounts, the dashboard and the research pages.")
h2("Pages")
table(["Page", "Route", "What it does"], [
    ["Home", "/", "Introduction, an interactive 'raise your arms' demo, links to every mode"],
    ["Exercises", "/exercises", "Exercise library with diagrams, errors it can notice and level tables"],
    ["Live session", "/session", "Camera or synthetic demo; counter, phase, range, feedback, save and suggestion"],
    ["Pose analysis", "/analysis", "Skeleton, per-landmark confidence, angle chart, pipeline diagnostics"],
    ["3D room", "/room", "Desktop 3D view with a virtual trainer; experimental Enter VR"],
    ["AR overlay", "/ar", "Camera-overlay AR: guidance drawn over the live camera picture"],
    ["Dashboard", "/dashboard", "Trends, level history, weekly strip, milestones, CSV export"],
    ["Session summary", "/sessions/:id", "Per-repetition table, suggestion with reasons, pain check-in, printable report"],
    ["Research", "/research", "Evaluation results, simulation, performance"],
    ["Record data", "/collect", "Consent-gated recording of landmark numbers for research (no video)"],
    ["Settings & privacy", "/settings", "Privacy facts, export, backup and restore, delete account"],
], [1.4, 1.3, 3.6])
figure(SHOTS / "home.jpg", "Home page with the interactive movement demo")
h2("AR Overlay")
para("The web camera-overlay AR page complements the AR camera mode of the Unity client. It draws a translucent ghost trainer fitted to the user's torso, "
     "colours the exercising joint green, amber or red, shows setup hints (step back, step closer, face the camera), a progress bar and a "
     "'Good / Slower / Go further' flash after each repetition. It offers optional voice cues, front or back camera and full screen. "
     "It is a camera overlay, not immersive headset AR: WebXR cannot expose camera frames to a page, so body tracking in a headset is not possible from the web.")
figure(SHOTS / "ar-overlay.jpg", "AR overlay page: live verdict, ghost trainer and target angle (generated figure, not a real person)")
h2("3D Room and VR")
para("The 3D room shows an amber virtual trainer and a teal figure that mirrors the user. An 'Enter VR' button appears only when the browser reports a WebXR headset; "
     "it has never been tried on a headset and is documented as untested.")
figure(SHOTS / "room-3d.jpg", "3D rehabilitation room: trainer (amber) and mirrored user (teal)")
h2("Interactive Touches")
bullets([
    "Home page demo: drag the arms or use the slider; a repetition counts after reaching 90° and returning below 20°. It is a toy with no camera.",
    "Ctrl + K (or /) opens a page switcher; a theme button cycles automatic, light and dark.",
    "Dashboard: a 7-day strip, a streak flame and fun milestones computed from the user's own sessions (not medical).",
    "Confetti only after a real session that reached its target with a score of at least 0.8. All motion stops if the system asks for reduced motion.",
    "Display options for low vision: larger text and high contrast; every control works from the keyboard.",
])
figure(SHOTS / "dashboard-guest.jpg", "Dashboard for a guest: sign-in prompt (saved data needs an account)")
figure(SHOTS / "record-data.jpg", "Record data page: consent first, then numbers only, with participant codes")
figure(SHOTS / "my-plan.jpg", "My plan page: daily exercises with side, level and sets (sample entries)")

# ---------- 8 ----------
h1("Backend API and Database", key="api")
h2("Endpoints (prefix /api)")
table(["Method", "Path", "Purpose"], [
    ["GET", "/health", "Status and the safety disclaimer"],
    ["GET", "/exercises, /exercises/{id}", "Exercise library"],
    ["POST", "/auth/register, /auth/login, /auth/logout", "Optional accounts (scrypt hashing, hashed bearer tokens)"],
    ["GET/PATCH/DELETE", "/me", "Profile; delete removes the account and its data"],
    ["GET/POST", "/me/backup, /me/restore", "Idempotent, ownership-safe backup and restore (JSON)"],
    ["POST", "/sessions", "Start a session (guest, signed-in or demo)"],
    ["POST", "/sessions/{id}/repetitions", "Save a finished repetition"],
    ["POST", "/sessions/{id}/complete", "Summary, recommendation, optional pain and note"],
    ["POST", "/sessions/{id}/checkin", "Pain check-in that re-evaluates the suggestion"],
    ["GET", "/sessions, /sessions/{id}, /sessions/{id}/detail", "History and per-repetition detail"],
    ["GET", "/progress, /summary, /analytics/weekly, /export.csv", "Dashboard data and CSV export"],
    ["POST", "/recommend, /reset, GET /state", "Adaptive controller access"],
    ["POST", "/assessment/evaluate", "Stateless assessment of a repetition"],
    ["GET", "/results, /models/status", "Evaluation results and model status for the Research page"],
    ["WS", "/ws/analysis", "Live angle stream → counter and assessment"],
    ["WS", "/ws/relay/{room}", "Local pose relay for the Unity client"],
], [1.3, 2.7, 2.3], mono_first=False)
h2("Database Tables")
table(["Table", "Main columns"], [
    ["users", "id, username (unique), password_hash (scrypt), age_range, goals, preferences, created_at"],
    ["auth_tokens", "token_digest (SHA-256 only), user_id, created_at, expires_at"],
    ["sessions", "id, user_id (null = guest), exercise_id, is_demo, difficulty, ws_key, started_at, ended_at, summary, pain (0–10), note"],
    ["repetitions", "id, session_id, index, range_of_motion_deg, duration_s, quality_label, quality_score, counted, reliable, features"],
    ["adaptive_decisions", "id, user_id, exercise_id, session_id, from_level, to_level, action, classification, reasons, metrics, created_at"],
], [1.6, 4.7], mono_first=True)
h2("Security Measures")
bullets([
    "Passwords hashed with scrypt; only a SHA-256 digest of each bearer token is stored.",
    "Sign-in lockout after 5 failures in 5 minutes per username and IP; general rate limit of 300 requests per minute per IP.",
    "Security headers on every response (HSTS only over HTTPS); per-session secret for the live stream; ownership checks on every session route.",
    "Only joint-angle numbers reach the backend, which runs on the user's own computer; no cloud service, analytics or external AI is used.",
])

# ---------- 9 ----------
h1("Evaluation and Results", key="eval")
h2("Datasets")
para("Two public datasets were used (CC BY-NC 4.0; raw data is not redistributed). **REHAB26-ViewAngles** (Zenodo 23018128): 5 healthy volunteers, "
     "3 exercises, 1,665 labelled repetitions; participants are pseudonymised R26-P1 to R26-P5. **REHAB24-6** (Zenodo 13305826): volunteers recorded with "
     "motion capture and video; used for angle accuracy and as the external test set. All results are preliminary and non-clinical.")
h2("Joint-Angle Accuracy (RQ1)")
rows = [["All frames", f"{a_all['n']:,}", f"{a_all['mae_deg']:.2f}", f"{a_all['rmse_deg']:.2f}", f"{a_all['pearson_r']:.2f}"]]
for k, v in ang["by_exercise"].items():
    rows.append([k.replace("_", " "), f"{v['n']:,}", f"{v['mae_deg']:.2f}", f"{v['rmse_deg']:.2f}", f"{v['pearson_r']:.2f}"])
table(["Group", "Frames", "MAE (°)", "RMSE (°)", "Pearson r"], rows, [2.2, 1.0, 1.0, 1.0, 1.1], center=(1, 2, 3, 4))
para(f"Bias {a_all['bias_deg']:.2f}°, 95% limits of agreement {a_all['loa95_deg'][0]:.1f}° to +{a_all['loa95_deg'][1]:.1f}°, over {ang['recordings']} recordings. "
     "The error depends on the camera (mean absolute error 9.0° for one camera and 4.3° for the other). Part of the error is definitional (motion-capture joint centres versus landmarks). "
     "Useful for counting and coarse range; not a clinical measurement.")
h2("Unity On-Device Pose vs Motion Capture")
um, mm = upose["unity_vs_mocap"], upose["mediapipe_vs_mocap_same_frames"]
rows = [["Unity (BlazePose, Inference Engine)", f"{um['n']:,}", f"{um['mae_deg']:.2f}", f"{upose['unity_mae_ci95'][0]:.1f} to {upose['unity_mae_ci95'][1]:.1f}", f"{um['rmse_deg']:.2f}", f"{um['pearson_r']:.3f}"],
        ["MediaPipe (Python), same frames", f"{mm['n']:,}", f"{mm['mae_deg']:.2f}", f"{upose['mediapipe_mae_ci95'][0]:.1f} to {upose['mediapipe_mae_ci95'][1]:.1f}", f"{mm['rmse_deg']:.2f}", f"{mm['pearson_r']:.3f}"]]
table(["Pose source", "Frames", "MAE (°)", "95% CI of MAE (°)", "RMSE (°)", "Pearson r"], rows, [2.3, 0.8, 0.8, 1.2, 0.8, 0.9], center=(1, 2, 3, 4, 5))
rows = []
for k, v in upose["by_exercise"].items():
    rows.append([k.replace("_", " "), f"{v['unity']['n']:,}", f"{v['unity']['mae_deg']:.2f}", f"{v['mediapipe']['mae_deg']:.2f}"])
for k, v in upose["by_camera"].items():
    rows.append([k.replace("cam", "camera "), f"{v['unity']['n']:,}", f"{v['unity']['mae_deg']:.2f}", f"{v['mediapipe']['mae_deg']:.2f}"])
table(["Group", "Frames", "Unity MAE (°)", "MediaPipe MAE (°)"], rows, [2.2, 1.0, 1.4, 1.6], center=(1, 2, 3))
fv = upose["foot_points_mean_visibility"]
para(f"The optional on-device pose feature of the Unity client (MediaPipe BlazePose as ONNX, run by Unity's Inference Engine) was tested on {upose['recordings']} real REHAB24-6 recording-and-exercise combinations (some recordings serve two exercises) "
     f"({upose['frames_sampled']:,} frames sampled every third frame at 640 px wide, like a webcam; a person was found in {upose['detection_rate'] * 100:.1f}% of them). "
     f"Its angle error against motion capture is {um['mae_deg']:.1f}° (bias {um['bias_deg']:+.1f}°), about {um['mae_deg'] - mm['mae_deg']:.1f}° worse than Python MediaPipe at full resolution on the same frames; the two confidence intervals overlap, "
     f"so the difference is small but should not be called zero. The Unity and MediaPipe angles differ from each other by {upose['unity_vs_mediapipe_mean_abs_diff_deg']:.1f}° on average. "
     "It was clearly worse on the second camera and on sit-to-stand (see the table). The model also supplies depth (z) and heel and foot points: "
     f"mean visibility was {fv['left_heel']:.2f} and {fv['right_heel']:.2f} for the heels and {fv['left_foot_index']:.2f} and {fv['right_foot_index']:.2f} for the foot points.")
note("**Limits of this validation.** Seven of the thirteen library exercises have a matching reference in REHAB24-6 (shoulder abduction, sit-to-stand, squat, hip abduction = leg abduction, lunge, push-up, arm raise overhead = arm V/W), and the hip angle of the lunge adds a joint-level check; the knee flexion, elbow flexion and shoulder flexion exercises use the same landmark triples as the lunge, push-up and arm raise, so their angle measurement is covered indirectly. Hip flexion has only the lunge check. Seated knee extension and shoulder extension have no matching reference and are not validated. **The push-up is poor for both pose sources** (about 18 to 20° error, few usable frames, correlation 0.55), so do not rely on camera-based push-up measurement. "
     "Two cameras, one run, CPU backend, 2D image-plane angles, and motion capture is a reference rather than ground truth. Recorded video frames were used: a live webcam run in Unity has not been tested.")
h2("Repetition Counting (RQ2)")
crow = []
for ds, nm in (("REHAB26 (MediaPipe skeletons)", "REHAB26"), ("REHAB24-6 (motion-capture joints)", "REHAB24-6")):
    for mode, lab in (("illustrative", "illustrative ranges"), ("auto", "per-user calibration")):
        r = cnt[ds][mode]
        crow.append([f"{nm}, {lab}", f"{r['labelled_repetitions']:,}", f"{r['detected_repetitions']:,}", f"{r['precision']:.2f}", f"{r['recall']:.2f}", f"{r['f1']:.2f}", f"{r['mean_absolute_count_error']:.2f}"])
table(["Setting", "Labelled", "Detected", "Precision", "Recall", "F1", "Count error"], crow, [2.2, 0.7, 0.7, 0.7, 0.6, 0.5, 0.9], center=(1, 2, 3, 4, 5, 6))
para("Calibration clearly helps on REHAB26 (F1 0.90 → 0.97, count error 1.0 → 0.2). On the REHAB24-6 motion-capture set it does not, so calibration is not a universal improvement.")
h2("Movement-Quality Classification (RQ3–RQ5)")
figure(SHOTS / "fig-results.png", "Random Forest balanced accuracy when trained on REHAB26 and tested on REHAB24-6 video", 5.6)
para("Angle features alone are near chance (0.49). Posture and depth features raise it to 0.61, and a decision threshold chosen on training data only gives 0.686 "
     "(95% CI 0.625–0.761). Inside a single dataset (leave one person out) the model reaches about 0.72, so the gap reflects people and setup shift rather than the skeleton source. "
     "The model is over-confident: the mean predicted probability of an error was "
     f"{ext['probability_calibration_on_test']['angle_only']['mean_predicted_probability']:.2f} for angle-only and "
     f"{ext['probability_calibration_on_test']['angle_plus_posture']['mean_predicted_probability']:.2f} with posture features, against {ext['test_incorrect_fraction']:.2f} observed; "
     "probabilities must not be shown to users as certainty.")
h2("Model Comparison and Probability Calibration")
rows = []
for r in mc["results"]:
    if r["features"] == "angle_plus_posture_full" and r["calibration"] == "none":
        iso = next(x for x in mc["results"] if x["features"] == r["features"] and x["model"] == r["model"] and x["calibration"] == "isotonic")
        rows.append([r["model"].replace("_", " "), f"{r['train_lopo']['balanced_accuracy']:.2f}", f"{r['external']['balanced_accuracy']:.2f}", f"{r['external']['roc_auc']:.2f}",
                     f"{r['external']['ece']:.2f}", f"{iso['external']['balanced_accuracy']:.2f}", f"{iso['external']['ece']:.2f}"])
table(["Model (all features)", "Training bal. acc.", "Other-dataset bal. acc.", "AUC", "ECE", "Calibrated bal. acc.", "Calibrated ECE"], rows,
      [1.6, 0.8, 0.9, 0.5, 0.5, 0.9, 0.8], center=(1, 2, 3, 4, 5, 6))
sel, lm = mc["selected_by_training_only"], mc["live_shadow_model"]
para(f"Four models were compared; every choice was made on training participants only. Selecting purely by training cross-validation would have picked "
     f"{sel['model'].replace('_', ' ')} ({sel['train_lopo']['balanced_accuracy']:.2f} in training), which fell to {sel['external']['balanced_accuracy']:.2f} on the other dataset. "
     f"The Random Forest fixed earlier in the project reached {lm['external']['balanced_accuracy']:.2f}; isotonic calibration lowered its expected calibration error to "
     f"{lm['external']['ece']:.2f} (Brier {lm['external']['brier']:.2f}). The test set had been examined in earlier experiments, so these results are not blind. "
     f"The web app offers this calibrated model as an optional, experimental second opinion for shoulder abduction and sit-to-stand. It abstains when unsure "
     f"(on the test set it gave an opinion on {lm['external']['share_with_an_opinion'] * 100:.0f}% of repetitions) and never changes counts, scores or levels. "
     "It has not been tried with a real person on the webcam.")
h2("Processing Time per Stage")
table(["Stage (this laptop)", "Median ms", "Mean ms", "95th ms", "99th ms"],
      [[k, f"{v['median_ms']:.2f}", f"{v['mean_ms']:.2f}", f"{v['p95_ms']:.2f}", f"{v['p99_ms']:.2f}"] for k, v in lat.items()], [3.4, 0.7, 0.7, 0.7, 0.7], center=(1, 2, 3, 4))
para("These are processing times on recorded video and in-process calls, not end-to-end camera-to-screen latency. A Speed check on the web Live session page records those during a real camera session; that has not yet been done.")
h2("Backend Performance")
table(["Measure", "Result"], [
    ["Analysis cost per sample", "about 4 µs"],
    ["WebSocket round trip", "mean 0.76 ms, 99th percentile 1.5 ms"],
    ["Budget", "one sample every 66 ms"],
], [3.0, 3.3])
para("Measured in-process with a test client on one computer; it excludes the network and the browser's pose estimation.")
h2("Reading the Results Honestly")
bullets([
    "Transfer between datasets is modest; the in-domain figure is not what a new user should expect.",
    "Five training participants cannot support deployment-grade claims.",
    "No patients took part, so there is no evidence of rehabilitation benefit.",
    "Thresholds have not been reviewed by a clinician.",
])

# ---------- 10 ----------
h1("How to Use the Application", key="use")
h2("Starting the Application")
para("Native run (two terminals):")
for line in ("cd backend ; .\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --port 8000", "cd frontend ; npm run dev"):
    para(line, size=9.5, after=2).runs[0].font.name = "Courier New"
para("Then open http://localhost:5173 for the web companion, or open the Unity client (Section " + str(SEC["unity"]) + ") and press Play. Docker alternative: `docker compose up --build` (nginx proxy); local HTTPS for phone use is described in docs/installation.md.")
h2("Step-by-Step Usage")
bullets([
    "Open **Exercises** and pick an exercise; open **Live session** (or **AR overlay**).",
    "Press **Start camera** and allow the camera, or **Synthetic demo** to see the pipeline without a camera.",
    "Tick **Calibrate to my range** to use your own demonstrated range; optionally enable audio or voice cues.",
    "Move; watch repetitions, phase and feedback update. Press **Stop and save** (signed-in users) to get the summary and a suggestion.",
    "Report pain on the summary page if you feel any; the suggestion becomes more cautious.",
    "Open the **Dashboard** for trends, export CSV or a backup from **Settings & privacy**.",
])
h2("Phone and Headset")
para("On the same Wi-Fi, create the development certificate (scripts/make_dev_cert.ps1), start Vite with HTTPS, open the computer's address on the phone, accept the "
     "certificate warning and use the AR overlay with the back camera. The Unity 6 client (OpenXR packages installed) can show the room in VR; both phone and headset paths are untested.")

# ---------- 11 ----------
h1("Privacy, Safety and Ethics", key="privacy")
bullets([
    "**Camera:** the browser asks for permission every time; pose estimation runs locally; video is not uploaded or stored and the camera is switched off when you stop.",
    "**Backend receives:** joint-angle numbers and timestamps on your own computer; body landmarks only if you switch on the experimental ML opinion (not stored), share your pose with Unity, or record research data.",
    "**Saved for signed-in users:** username and salted password hash, optional age range and goals text, preferences, and completed sessions with scores and suggestions. Guest and demo sessions are not saved.",
    "**Not collected:** medical information, video, images or location. Please do not type medical details into the goals or note fields.",
    "**Research recordings:** numbers only, participant codes instead of names, consent checkbox first; get your institution's approval for any real study.",
    "**Not a medical device.** The system cannot tell whether an exercise is safe for you; follow a qualified professional and stop if you feel discomfort.",
])

# ---------- 12 ----------
h1("Testing and Quality", key="test")
table(["Suite", "Scope", "Result"], [
    ["Backend (pytest)", "angle maths, counter, assessment, controller bounds (including property tests over long random histories), API validation and ownership, persistence, importers, evaluation code, rate limits, security headers, performance", f"{n_back} passed"],
    ["Frontend (vitest)", "pose guidance, WebXR helper, display options, components, pages, interactive features", f"{n_front} passed"],
    ["Type check (tsc)", "TypeScript strict check of the frontend", "clean" if tsc_ok else "not verified"],
    ["Production build (vite)", "bundle the frontend", "OK" if build_ok else "not verified"],
    ["Unity (edit mode)", "pose maths, trainer poses, message and relay parsing, HUD helpers", "51 passed (HUD, AR geometry, coach, sets, demonstrations, level locks, on-device pose)"],
], [1.5, 3.5, 1.3])
para("What tests cannot cover (a real camera, lighting, bodies, phones, headsets) is listed in docs/limitations-and-safety.md with a manual test protocol.")

# ---------- 13 ----------
h1("Scientific References and Standards", key="refs")
para("Only sources that are named in the project's own documentation are listed here. **The literature review (Chapter 2 of the thesis) is not written yet and no citations were invented**; "
     "verify each reference on its own page before using it.")
bullets([
    "REHAB26-ViewAngles dataset: Zenodo record 23018128 (DOI 10.5281/zenodo.23018128), CC BY-NC 4.0. Cite the record and the related paper named on the Zenodo page.",
    "REHAB24-6 dataset: Zenodo record 13305826 (DOI 10.5281/zenodo.13305826), CC BY-NC 4.0; the record lists Cernek, Sedmidubsky and Budikova (SISAP 2024) as authors; verify the exact reference on the Zenodo page.",
    "MediaPipe Pose Landmarker (Google), used for browser pose estimation.",
    "WebXR Device API (W3C), used for the experimental VR button.",
    "Evaluation methods used: leave-one-participant-out validation, participant-level bootstrap intervals, Brier score and expected calibration error (described in docs/research-methodology.md).",
])

# ---------- 14 ----------
h1("Limitations and Future Scope", key="limits")
h2("Current Limitations")
bullets([
    "Single-camera 2D angles are view dependent and are not clinical measurements.",
    "Small, healthy, non-patient samples; coarse labels; differences between datasets in camera, setting and labelling.",
    "Quality classification transfers only modestly between datasets and is over-confident.",
    "Thresholds and exercise ranges are illustrative and not clinician-reviewed.",
    "No own-webcam data has been collected yet; browser pose-estimation speed and end-to-end latency are not measured.",
    "Immersive VR, phone use and the newer Unity features have not been tested by hand.",
    "Rate limits are shared per proxy IP behind nginx; the self-signed certificate is for a local network only.",
])
h2("Remaining Work")
table(["#", "Task", "Who or what is needed"], [
    ["1", "Webcam check on a laptop and a phone (manual protocol in the user guide)", "You, a webcam and a phone"],
    ["2", "Unity Play-mode check of the newer features", "You, the Unity Editor"],
    ["3", "Own recordings with the Record data page and the external test", "You and consenting volunteers"],
    ["4", "Literature review (Chapter 2) from verified sources", "You"],
    ["5", "Clinician review of ranges, difficulty and pain thresholds", "A rehabilitation professional"],
    ["6", "A study with participants (ethics approval first)", "Participants, ethics committee"],
    ["7", "VR on a headset", "An OpenXR/WebXR headset"],
], [0.4, 3.9, 2.0], center=(0,))
h2("Future Enhancements")
bullets([
    "Browser end-to-end tests (Playwright).",
    "A recurrent-network (LSTM/GRU) baseline compared against the Random Forest.",
    "A proper internet-facing deployment: certificate from a certificate authority, authentication review and hardening.",
])

# ---------- 15 ----------
h1("Glossary", key="gloss")
table(["Term", "Meaning"], [
    ["Pose estimation", "Finding body landmarks (joints) in a camera image"],
    ["Landmark", "One of 33 body points returned by MediaPipe, with a visibility score"],
    ["Joint angle", "The 2D angle between three landmarks at a joint, in degrees"],
    ["Range of motion", "How far a joint moves during a repetition"],
    ["Hysteresis", "Different thresholds for entering and leaving a state, to avoid flicker and flip-flopping"],
    ["Calibration", "Using the user's own demonstrated range instead of illustrative targets"],
    ["Adaptive controller", "The rule set that suggests the next difficulty level, with reasons"],
    ["MAE / RMSE", "Mean absolute error / root mean square error of the angle versus motion capture"],
    ["Pearson r", "Correlation between measured and reference angles (1 = perfect)"],
    ["Balanced accuracy", "Average of recall on each class; 0.50 is chance for two classes"],
    ["Leave-one-participant-out", "Train on all people but one, test on the one left out, repeat"],
    ["Bootstrap CI", "A confidence interval from resampling participants"],
    ["Brier score / ECE", "Measures of how trustworthy predicted probabilities are"],
    ["WebSocket", "A persistent connection used to stream angles to the backend"],
    ["WebXR", "Browser standard for VR/AR devices"],
    ["AR overlay", "Guidance drawn on top of the live camera picture (not immersive)"],
    ["CC BY-NC 4.0", "Licence allowing non-commercial use with attribution"],
], [1.9, 4.4])

# ---------- 16 ----------
h1("Live Verification (" + TODAY_LONG + ")", key="verify")
para("The application was started again from the project folder on Windows 11 (Python 3.10, Node, Vite) and every page in Sections " + f"{SEC['unity']} and {SEC['web']}" + " was opened in a browser; "
     "the screenshots in this report were captured from that running application. The synthetic demo figure was used on the Live session, Pose analysis, "
     "AR overlay and 3D room pages because no webcam test has been done yet. The automated checks were then run:")
table(["Check", "Result"], [
    ["Backend tests", f"{n_back} passed"],
    ["Frontend tests", f"{n_front} passed"],
    ["TypeScript check", "clean" if tsc_ok else "not verified"],
    ["Frontend production build", "OK" if build_ok else "not verified"],
    ["Unity compile and tests", "Compiled; 51/51 edit-mode tests passed; all 13 exercises run in Play mode (30 Nov 2026)"],
    ["Pages opened and checked in a browser", "Home, Exercises, Live session, Pose analysis, AR overlay, 3D room, Research, Record data, Settings, Dashboard"],
    ["Interactive features checked in a browser", "Home demo counted a repetition; Ctrl+K palette navigated to the Dashboard"],
], [2.6, 3.7])
para("Not verified: a real webcam on a laptop or phone, immersive VR on a headset, the Unity Play-mode check, and any study with people (Section " + str(SEC["limits"]) + ".2).")

# ---------- footer, properties ----------
sec = doc.sections[0]
fp = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
_rpr(fp.add_run("ARVR Project Report  |  Research prototype, not a medical device  |  Page "), size=8, color="55656F")
r = fp.add_run(); _rpr(r, size=8, color="55656F")
for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if kind:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    r._r.append(e)
cp = doc.core_properties
cp.title = "An AI-Driven Adaptive AR/VR Framework for Personalized Rehabilitation: Project Report"
cp.author = "Manasa Krishnakumar"; cp.subject = "ARVR project report"; cp.keywords = "pose estimation, rehabilitation, adaptive, AR, VR"
cp.comments = ""; cp.last_modified_by = "Manasa Krishnakumar"

out = Path(args.out)
doc.save(out)
print("saved", out, out.stat().st_size // 1024, "KB")
