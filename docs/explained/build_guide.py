"""Builds docs/PROJECT_EXPLAINED.pdf: a plain-English, in-depth guide with diagrams.
Run: python docs/explained/build_guide.py   (needs Microsoft Edge for printing)"""
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "PROJECT_EXPLAINED.pdf"
PAGE = HERE / "guide.html"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

FILL = {"a": "#e0f2fe", "b": "#dcfce7", "c": "#fef3c7", "d": "#f3e8ff", "e": "#fee2e2"}


def box(x, y, w, h, title, sub="", c="a"):
    lines = sub.split("|") if sub else []
    top = y + h / 2 - (len(lines) * 13) / 2 + 4
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{FILL[c]}" stroke="#334155"/>'
    s += f'<text x="{x + w / 2}" y="{top}" text-anchor="middle" font-weight="bold" font-size="12">{html.escape(title)}</text>'
    for i, ln in enumerate(lines):
        s += f'<text x="{x + w / 2}" y="{top + 14 + i * 13}" text-anchor="middle" font-size="10.5">{html.escape(ln)}</text>'
    return s


def arrow(x1, y1, x2, y2, label="", dx=0, dy=-5):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#334155" stroke-width="1.5" marker-end="url(#h)"/>'
    if label:
        s += f'<text x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle" font-size="10" fill="#475569">{html.escape(label)}</text>'
    return s


def svg(h, body, caption):
    return (f'<figure><svg viewBox="0 0 700 {h}" width="100%"><defs><marker id="h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker></defs>{body}</svg>'
            f'<figcaption>{caption}</figcaption></figure>')


def flow(items, caption, per_row=4, c="a"):
    w, h, gap = (700 - (per_row - 1) * 26) / per_row, 62, 26
    body, rows = "", (len(items) + per_row - 1) // per_row
    for i, (t, s) in enumerate(items):
        r, k = divmod(i, per_row)
        x, y = k * (w + gap), r * (h + 30) + 2
        body += box(x, y, w, h, t, s, c)
        if i + 1 < len(items):
            if k < per_row - 1:
                body += arrow(x + w, y + h / 2, x + w + gap, y + h / 2)
            else:  # wrap to the next row
                body += (f'<path d="M{x + w / 2} {y + h} v15 H{w / 2} v15" fill="none" stroke="#334155" stroke-width="1.5" marker-end="url(#h)"/>')
    return svg(rows * (h + 30) - 24, body, caption)


def table(head, rows):
    t = "<table><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr>"
    return t + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


def code(src, path):
    return f'<div class="path">{path}</div><pre>{html.escape(src.strip(chr(10)))}</pre>'


# ---------------------------------------------------------------- diagrams
ARCH = svg(330, "".join([
    box(10, 10, 200, 90, "Unity app (main)", "webcam + BlazePose in Unity|3D room, trainer, AR camera|C# scripts", "b"),
    box(490, 10, 200, 90, "Web app", "webcam + MediaPipe in browser|React + TypeScript|dashboard, WebXR", "a"),
    box(230, 140, 240, 90, "Backend (the brain)", "Python FastAPI|counting, rules, live coach,|adaptive level", "c"),
    box(250, 270, 200, 50, "SQLite database", "users, sessions, repetitions", "d"),
    arrow(180, 100, 270, 140, "joint angle", -48), arrow(520, 100, 430, 140, "joint angle", 48),
    arrow(350, 230, 350, 270, "save", 22, 4),
    arrow(490, 40, 212, 40, "optional relay of body points (room code)"),
]), "Figure 1. System architecture. Both apps send numbers to one backend, so counting and feedback are identical in both.")

PIPE = flow([("1. Camera", "a video frame"), ("2. Pose model", "33 body points"), ("3. Joint angle", "from 3 points"),
             ("4. Smoothing", "removes jitter"), ("5. Calibration", "learns your range"), ("6. Rep counter", "state machine"),
             ("7. Assessment", "was it correct?"), ("8. Feedback", "words, colour, voice"), ("9. Score", "points, stars"),
             ("10. Save", "session summary"), ("11. Adapt", "next level"), ("12. Progress", "charts, report")],
            "Figure 2. Methodology: what happens from the camera to your progress chart.")

STATES = svg(190, "".join([
    box(5, 60, 130, 56, "REST", "waiting", "a"), box(195, 60, 130, 56, "MOVING OUT", "progress ≥ 15%", "c"),
    box(385, 60, 130, 56, "TARGET", "range reached", "b"), box(565, 60, 130, 56, "RETURNING", "coming back", "d"),
    arrow(135, 88, 195, 88), arrow(325, 88, 385, 88), arrow(515, 88, 565, 88),
    '<path d="M630 116 V165 H70 V118" fill="none" stroke="#334155" stroke-width="1.5" marker-end="url(#h)"/>',
    '<text x="350" y="180" text-anchor="middle" font-size="10.5">back below 15% → one repetition finished and counted</text>',
    '<path d="M250 60 V25 H80 V58" fill="none" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="4" marker-end="url(#h)"/>',
    '<text x="170" y="18" text-anchor="middle" font-size="10.5" fill="#b91c1c">came back too early: not counted</text>',
]), "Figure 4. The repetition counter is a state machine.")

DECIDE = svg(400, "".join(
    box(20, 10 + i * 65, 330, 45, q, "", "c") + box(470, 10 + i * 65, 210, 45, r, "", col) + arrow(350, 32 + i * 65, 470, 32 + i * 65, "yes")
    + arrow(185, 55 + i * 65, 185, 75 + i * 65, "no", 16, 4)
    for i, (q, r, col) in enumerate([("Body visible in less than 70% of frames?", "Pose not detected clearly", "d"),
                                     ("Did not reach the needed range?", "Not far enough / incomplete", "e"),
                                     ("Faster than the level's minimum time?", "Too fast", "e"),
                                     ("Longer than 60 seconds?", "Stalled", "e"),
                                     ("More than 2 extra back-and-forth moves?", "Uncontrolled", "e")])
) + box(20, 335, 330, 45, "ACCEPTABLE (correct)", "slow is fine", "b"),
    "Figure 5. How each repetition is judged. The checks run top to bottom.")

ADAPT = flow([("Session ends", "repetitions + pain 0-10"), ("Measure", "quality, errors,|completion"), ("Classify", "good / neutral /|poor / severe"),
              ("Suggest", "up, same, down|or pause")], "Figure 6. Adaptive difficulty. The level moves by one step, only between sessions.", c="c")

AR = flow([("Camera picture", "your live video"), ("Pose estimation", "where your body is"), ("Scale the ghost", "match shoulders|and torso length"),
           ("Draw on top", "skeleton, trainer,|joint colour")], "Figure 7. How the AR overlay stays on your body.", c="b")

SEQ = svg(250, "".join(
    box(20, 5, 170, 36, "App (Unity or web)", "", "a") + box(510, 5, 170, 36, "Backend", "", "c")
    + '<line x1="105" y1="41" x2="105" y2="245" stroke="#94a3b8" stroke-dasharray="4"/><line x1="595" y1="41" x2="595" y2="245" stroke="#94a3b8" stroke-dasharray="4"/>'
    + "".join(arrow(*((105, y, 595, y) if d else (595, y, 105, y)), t) for y, d, t in [
        (70, True, "1. create session (REST)"), (100, True, "2. open WebSocket /api/ws/analysis"), (130, False, "3. hello: target reps"),
        (160, True, "4. {t, angle} about 15 times a second"), (190, False, "5. state: phase, count, live cue"),
        (215, False, "6. rep: label, score, feedback"), (240, True, "7. complete session (REST)")])
    for _ in [0]), "Figure 8. The conversation between an app and the backend.")

# ---------------------------------------------------------------- text
S = []
S.append("""
<h1>My project, explained from zero</h1>
<p class="sub">An AI-Driven Adaptive AR/VR Framework for Personalized Rehabilitation Using Vision-Based Human Pose Estimation</p>
<h2>1. The idea in one minute</h2>
<p>A person who is recovering from an injury has to do exercises at home. At home nobody watches them, so they may do the movement wrong,
stop early, or not know whether they are improving. This project is a <b>virtual exercise coach</b>. A normal webcam watches the person,
an AI model finds the joints of the body, the software measures the angle of the joint, counts repetitions, says immediately whether the
movement is right or wrong, and slowly makes the exercise harder when the person does well.</p>
<p><b>No sensors, no markers, no special hardware.</b> It is a research prototype, not a medical device, and it was not tested on patients.</p>
<h3>Meaning of the words in the title</h3>""")
S.append(table(["Word", "What it means here"], [
    ["AI-driven", "A trained neural network (BlazePose / MediaPipe) finds 33 points on the body."],
    ["Adaptive", "The level changes according to how well you did in past sessions."],
    ["AR (augmented reality)", "Graphics (skeleton, see-through trainer) are drawn on top of your live camera picture, fixed to your body."],
    ["VR (virtual reality)", "A 3D exercise room that can be viewed in a headset (built, not tested on a headset)."],
    ["Personalized", "It first measures <i>your own</i> range of movement and counts against that."],
    ["Human pose estimation", "Finding where the shoulders, elbows, hips, knees and so on are in a picture."],
    ["Vision-based", "It uses only a camera."]]))

S.append("<h2 class='br'>2. Architecture: the three parts</h2>" + ARCH)
S.append(table(["Part", "Folder", "Job"], [
    ["Unity app (main software)", "<code>unity-client</code>", "The 3D room, trainer demonstration, your figure, AR camera, VR. Pose estimation on the device."],
    ["Web app", "<code>frontend</code>", "Live session in the browser, AR mode, 3D room, dashboard, progress report, research results."],
    ["Backend", "<code>backend</code>", "Counts repetitions, judges them, coaches live, suggests the next level, stores history."]]))
S.append("""<p><b>Why a separate backend?</b> If Unity and the web app each had their own rules they could disagree. One backend means one set of rules.</p>
<p><b>Privacy:</b> video is never saved or uploaded. Apps send joint angles to a backend on the same computer. Two optional features send body
points (numbers, not pictures): the relay that mirrors the web pose into Unity, and the experimental ML opinion. Neither stores them in the backend.</p>""")

S.append("<h2>3. Methodology: step by step</h2>" + PIPE)
S.append("""<h3>Step 1-2: Camera and pose estimation</h3>
<p>Each frame goes to a neural network that returns <b>33 landmarks</b>. Each has x, y, depth z and a <b>visibility</b> (confidence 0 to 1).
BlazePose works in two stages: a <i>detector</i> finds the person once, then a <i>landmark model</i> follows the body frame after frame.
The web app uses MediaPipe (lite model). Unity runs the same model family with Unity's Inference Engine.</p>
<h3>Step 3: Joint angle</h3>
<p>An exercise uses three points A-B-C, where B is the joint. Knee = hip, knee, ankle. The angle comes from the dot product:</p>
<p class="math">angle = arccos( (BA · BC) / (|BA| × |BC|) )</p>
<p>If any of the three points has confidence below 0.5, the answer is "no angle". The system never guesses.</p>""")
S.append(svg(150, "".join([
    '<line x1="200" y1="20" x2="260" y2="80" stroke="#2563eb" stroke-width="6"/><line x1="260" y1="80" x2="200" y2="135" stroke="#2563eb" stroke-width="6"/>',
    *[f'<circle cx="{x}" cy="{y}" r="7" fill="#0f172a"/>' for x, y in [(200, 20), (260, 80), (200, 135)]],
    '<text x="150" y="24" font-size="12">A = hip</text><text x="275" y="84" font-size="12">B = knee (angle here)</text><text x="135" y="140" font-size="12">C = ankle</text>',
    '<path d="M242 62 A26 26 0 0 0 242 97" fill="none" stroke="#dc2626" stroke-width="2"/>',
    '<text x="460" y="70" font-size="12">straight leg ≈ 170°</text><text x="460" y="92" font-size="12">bent knee ≈ 90°</text>']),
    "Figure 3. Knee angle from three landmarks."))
S.append("""<h3>Step 4: Smoothing</h3>
<p>Camera points shake. An <b>exponential moving average</b> is used (new value = 40% of the new angle + 60% of the old). A sudden jump above 60°
is ignored unless it keeps happening, in which case it is real movement.</p>
<h3>Step 5: Calibration (personalisation)</h3>
<p>For at least 5 seconds you move through your comfortable range. The system takes the 10th and 90th percentile of the angle as <i>your</i>
start and end. This matters for injured people who cannot reach a textbook angle. Repetitions done during calibration are replayed, so they still count.</p>
<p>The angle is then turned into <b>progress</b>: 0% = start, 100% = target. <span class="math">progress = (angle − start) / (target − start)</span></p>
<h3>Step 6: Counting repetitions</h3>""" + STATES)
S.append("<p>Small wobbles do not count: there is an 8° <b>hysteresis</b> (buffer) around the target, and anything shorter than 0.4 s is treated as noise.</p>")
S.append("<h3>Step 7: Assessment (right or wrong)</h3>" + DECIDE)
S.append("<p>Score of a repetition = (range reached ÷ range needed) × (time taken ÷ minimum time), each limited to 1. <b>Slow movement is never wrong</b>, "
         "because people recovering from injury move slowly.</p>")
S.append("<h3>Step 8: Live coaching while you move</h3>" + table(["What the system sees", "What it says"], [
    ["Body not visible", "\"I can't see you clearly.\""], ["Moving much too fast", "\"Slow down.\""],
    ["Going out", "\"Keep going.\" then \"A little further.\""], ["Turning back before reaching the range", "\"Wrong: not far enough.\""],
    ["At the target", "\"Correct! Hold it.\""], ["Coming back", "\"Good, now return slowly.\""],
    ["Moving the other arm or leg (web app)", "\"Wrong side: ...\""], ["Back leaning, where it should be upright (web app)", "\"Keep your back upright.\""]]))
S.append("<h3>Step 9: Score and stars</h3><p>10 points for a correct repetition, +2 for each correct one in a row, 5 for counted but imperfect. "
         "3 stars for 90% or more correct, 2 for 60%, 1 for at least one. It is a game for motivation, not a health measure.</p>")
S.append("<h3>Steps 10-11: Adaptive difficulty</h3>" + ADAPT + table(["Rule", "Value"], [
    ["Levels", "1: 5 reps, 60% range, 1.5 s minimum · 2: 8 reps, 75%, 1.2 s · 3: 10 reps, 90%, 1.0 s"],
    ["Level up only if", "2 good sessions in a row: at least 5 reliable reps, average score ≥ 0.85, errors ≤ 20%, all planned reps done"],
    ["Level down only if", "2 poor sessions in a row (score below 0.5 or more than half flagged)"],
    ["Pain 4 or more", "Level is not raised"], ["Pain 7 or more", "Suggests stopping"],
    ["Unclear camera data", "Level is never raised"]]))
S.append("<p>This is a <b>fixed, readable rule set</b>, not a neural network. In rehabilitation you must be able to explain why the level changed.</p>")

S.append("<h2>4. How it is AR and VR</h2>" + AR)
S.append(table(["Mode", "What you see", "Honest status"], [
    ["Unity AR camera", "Your webcam, your skeleton, a see-through trainer fitted to your body", "Built; not yet checked with a real person"],
    ["Web AR mode", "Same idea in the browser", "Built"],
    ["Immersive AR (WebXR)", "Phone back camera places a trainer on your floor", "Android Chrome only; not tested on a phone. iPhone does not support it"],
    ["VR (Unity OpenXR, web WebXR)", "3D room, panel and controllers", "Built; not tested on a headset"]]))
S.append("<p>The Unity AR is a <b>screen-space overlay registered to the body by pose estimation</b>. It does not use ARCore floor detection and needs no markers.</p>")

S.append("<h2 class='br'>5. Tools and technologies</h2>" + table(["Tool", "What it is", "Why used here"], [
    ["Unity 6 (6000.6.7f1)", "Engine for 3D, AR and VR apps", "Main software (course requirement)"],
    ["C#", "Unity's programming language", "All Unity scripts"],
    ["Unity Inference Engine 2.6 (earlier: Sentis)", "Runs neural networks inside Unity", "Pose estimation without internet"],
    ["BlazePose (ONNX)", "Google's body-pose model", "33 points with heels and feet"],
    ["OpenXR", "Standard for VR headsets", "VR mode in Unity"],
    ["Python 3.10", "Programming language", "Backend and experiments"],
    ["FastAPI + Uvicorn", "Web server framework and server", "REST and WebSocket API"],
    ["Pydantic", "Checks data is the right shape", "Rejects bad input"],
    ["SQLAlchemy + SQLite", "Database library and a one-file database", "History with no database server"],
    ["React 19 + TypeScript", "Builds web pages; JavaScript with types", "The web app"],
    ["Vite", "Development server and builder", "Runs the web app, forwards /api to the backend"],
    ["MediaPipe Tasks Vision", "Google's pose library for the browser", "Pose estimation in the web app"],
    ["three.js / react-three-fiber", "3D graphics in the browser", "3D room and avatar"],
    ["WebXR", "Browser standard for AR/VR", "Immersive AR and VR"],
    ["Recharts", "Charts", "Progress graphs"],
    ["scikit-learn", "Machine-learning library", "Random Forest and model comparison"],
    ["pytest, Vitest, Unity Test Runner", "Automated testing", "235 backend, 129 web, 51 Unity tests at last run"],
    ["Git + GitHub", "Version history and online copy", "Saves every change"],
    ["Blender", "3D modelling", "Not used; Unity satisfies the Unity/Blender requirement"]]))
S.append("""<h3>Two words you will be asked about</h3>
<p><b>REST API:</b> the app asks one question and gets one answer (log in, save a session). <b>WebSocket:</b> a line that stays open so both sides
send messages continuously, which is needed for live feedback.</p>""" + SEQ)

S.append("<h2 class='br'>6. The code, part by part</h2><h3>6.1 Joint angle</h3>")
S.append(code("""
ba = [getattr(a, k) - getattr(b, k) for k in "xyz"[:dim]]   # arrow from joint B to A
bc = [getattr(c, k) - getattr(b, k) for k in "xyz"[:dim]]   # arrow from joint B to C
na = math.sqrt(sum(v * v for v in ba))                      # length of each arrow
nc = math.sqrt(sum(v * v for v in bc))
cos = sum(p * q for p, q in zip(ba, bc)) / (na * nc)        # dot product
return math.degrees(math.acos(max(-1.0, min(1.0, cos))))    # angle in degrees
""", "backend/app/angle_calculation/angles.py"))
S.append("<h3>6.2 Repetition counter</h3>")
S.append(code("""
p = (angle - start) / (target - start)          # 0 = start, 1 = target
if phase == REST and p >= 0.15:          phase = MOVING_OUT
if phase == MOVING_OUT and p >= required: reached = True; phase = TARGET
if phase == TARGET and p < required - buffer:  phase = RETURNING
if phase == RETURNING and p < 0.15:      finish()   # counted if reached
""", "backend/app/repetition_detection/counter.py (simplified)"))
S.append("<h3>6.3 Right or wrong</h3>")
S.append(code("""
if f["reliability"] < MIN_RELIABILITY:      label = "insufficient_data"
if f["peak_progress"] < need:               label = "incomplete_repetition" or "insufficient_range"
if f["duration_s"] < min_dur:               label = "too_fast"
if f["duration_s"] > max(60, 20 * min_dur): label = "too_slow"       # stalled
if wobbles > MAX_EXTRA_REVERSALS:           label = "uncontrolled"
return "acceptable"
""", "backend/app/exercise_assessment/rules.py (simplified)"))
S.append("<h3>6.4 Exercises are data, not code</h3>")
S.append(code("""
{ "name": "Knee flexion",
  "landmarks": ["LEFT_HIP", "LEFT_KNEE", "LEFT_ANKLE"],
  "start_angle_deg": 170, "target_angle_deg": 90,
  "difficulty_levels": { "1": {"target_reps": 5, "range_fraction": 0.6, "min_rep_duration_s": 1.5}, ... } }
""", "backend/app/exercises/definitions/ (one file per exercise; shortened)"))
S.append("<p>So a new exercise needs a new file, not new program code. The 13 exercises: arm raise overhead, elbow flexion, hip abduction, hip flexion, "
         "knee extension, knee flexion, lunge, push-up, shoulder abduction, shoulder extension, shoulder flexion, sit-to-stand, squat. "
         "Push-up measurement is weak.</p>")
S.append("<h3>6.5 Unity sends the angle</h3>")
S.append(code("""
var json = $"{{\\"t\\":{time},\\"angle\\":{angle or null}}}";
await ws.SendAsync(bytes, WebSocketMessageType.Text, true, token);
// the backend, not Unity, counts and judges: the same pipeline the web app uses
""", "unity-client/Assets/Scripts/AnalysisClient.cs (shortened)"))
S.append("<h3>6.6 The web app's camera loop</h3>")
S.append(code("""
const frame = est.detect(video, ts);                 // MediaPipe: 33 points
const [a, b, c] = exercise.landmarks.map(n => iso[LANDMARK_INDEX[n]]);
angle = jointAngle(a, b, c);
if (ts - lastSend >= 66) socket.send(time, angle);   // about 15 times a second
""", "frontend/src/hooks/useExerciseStream.ts (shortened)"))
S.append("<h3 class='br'>6.7 Map of the code</h3>" + table(["File", "What it does"], [
    ["<code>unity-client/Assets/Scripts/RehabRoom.cs</code>", "Main scene: modes (trainer demo, manual slider, live from browser, on-device camera, AR camera), buttons, verdict, reps, score"],
    ["<code>BlazePoseEngine.cs, BlazeMath.cs, OnDevicePose.cs</code>", "Run the pose model on webcam frames"],
    ["<code>PoseMath.cs</code>", "Angle and the trainer figure"],
    ["<code>ArOverlay.cs, ArMath.cs</code>", "Draw and align the AR overlay"],
    ["<code>AnalysisClient.cs, SessionApi.cs</code>", "Talk to the backend"],
    ["<code>VrRig.cs</code>", "Headset view and controllers"],
    ["<code>backend/app/api/</code>", "Endpoints: analysis, sessions, login, analytics, relay"],
    ["<code>services/analysis.py</code>", "Joins smoothing, calibration, counting, rules and coach"],
    ["<code>feature_extraction/</code>", "Range, duration, speed, wobble of each repetition"],
    ["<code>personalization/controller.py, config.json</code>", "Adaptive level and its thresholds"],
    ["<code>database/db.py</code>", "Tables: users, login tokens, sessions, repetitions"],
    ["<code>core/security.py</code>", "Passwords stored as scrypt hashes, never as text"],
    ["<code>ml/</code>", "Research experiments on public datasets"],
    ["<code>frontend/src/pages/</code>", "PoseLab (live session), ARMode, Room3D, Dashboard, ProgressReport, PlanPage, Research"],
    ["<code>frontend/src/pose/</code>", "Pose, angles, posture and side checks, levels, score, speech"]]))

S.append("""<h2>7. The machine learning, and datasets</h2>
<p>There are two different kinds of AI here. Do not mix them up in a viva.</p>""" + table(["Model", "Job", "Who trained it"], [
    ["BlazePose / MediaPipe (neural network)", "Finds body points. This is the main AI.", "Google (pre-trained)"],
    ["Random Forest (calibrated)", "Optional second opinion: correct or not. Never changes the count, score or level.", "Trained in this project"]]))
S.append("""<p>Datasets: <b>REHAB26</b> (ViewAngles) for training and <b>REHAB24-6</b> (video and motion capture) for testing. Licence CC BY-NC 4.0,
non-commercial, so they are not uploaded to GitHub. Participants were healthy volunteers, not patients.</p>""")
S.append("<h2>8. Results (all preliminary, non-clinical)</h2>" + table(["Question", "Result", "Simple meaning"], [
    ["Angle accuracy, MediaPipe vs motion capture", "Mean error 8.0°, correlation 0.97", "Follows the movement well, not exact"],
    ["Angle accuracy, Unity pose (81 videos)", "8.0° (MediaPipe 6.9° on the same frames)", "Unity is slightly less accurate"],
    ["Repetition counting (1665 reps)", "F1 0.90 without calibration, 0.97 with", "Calibration clearly helps"],
    ["ML model on a new dataset", "Balanced accuracy about 0.69 at best (0.50 = coin toss)", "Weak, so it is only a second opinion"],
    ["Backend speed", "Round trip about 0.8 ms (in-process)", "Fast; excludes camera and network"],
    ["Pose speed on this laptop", "About 20 ms (web), 30 ms (Unity) per frame", "Real-time"]]))
S.append("<p>The older rule-based dataset figures in <code>docs/results</code> were computed before the latest rule changes (slow and wobble rules).</p>")

S.append("""<h2 class='br'>9. Limits and research gap</h2>
<p><b>Limits:</b> one camera sees in 2D, so movement towards the camera is measured badly; no patient trial; thresholds not reviewed by a
clinician; push-up is weak; VR headset, phone AR and Unity AR with a real person are not yet verified.</p>
<p><b>Research gap it addresses:</b> camera-based exercise tools often only count repetitions, use one fixed target for everybody, or hide
their decisions. This project combines, on ordinary hardware and locally: personal range calibration, live explanation of what is wrong,
a transparent and cautious adaptive level with pain limits, AR/VR in Unity, and honest testing on a different dataset. It does not claim to
be the first system to do any single one of these.</p>
<p><b>Future work:</b> clinician review, trial with patients, two cameras or depth for 3D, more training data, headset and phone testing.</p>
<h2>10. How to run it</h2>
<p>Double-click <code>start-demo.bat</code>. Keep both black windows open. In the browser: Live session → choose exercise → Start camera.
For Unity: open the <code>unity-client</code> folder in Unity Hub, open the scene and press Play. Full steps are in <code>HOW TO RUN.txt</code>.</p>
<h2>11. Viva questions and short answers</h2>""" + table(["Question", "Answer"], [
    ["Where is the AI?", "Pose estimation by a neural network, plus an optional Random Forest opinion."],
    ["How do you know it is right or wrong?", "Joint angle over time, checked against range, speed, control and visibility rules."],
    ["Why rules and not only deep learning?", "Explainable, safe, and there is too little patient data to train on."],
    ["How is it adaptive?", "Level changes by one step after two consistent sessions; pain can block it."],
    ["How is it personalised?", "It calibrates to your own range of movement."],
    ["Why is it AR?", "Virtual graphics are aligned on the live camera picture of your body."],
    ["Is it clinically validated?", "No. It is a research prototype."],
    ["Is video stored?", "No. Only numbers go to the backend on your own computer."],
    ["What if the person is slow?", "That is accepted. Only a repetition stuck for over 60 s is flagged."]]))
S.append("""<h2>12. 30-second summary to memorise</h2>
<p class="key">"My project is a camera-based virtual rehabilitation coach built mainly in Unity. A neural network finds 33 body points, we compute the
joint angle, learn the person's own range, count each repetition and tell them live whether it is correct. A transparent controller raises or
lowers the difficulty safely. It shows this with AR overlay and VR, with a web dashboard for progress. It is a research prototype."</p>""")

CSS = """@page{size:A4;margin:16mm 14mm} body{font:11pt/1.45 'Segoe UI',Arial,sans-serif;color:#0f172a;margin:0}
h1{font-size:23pt;margin:0 0 4px} h2{font-size:15pt;border-bottom:2px solid #0ea5e9;padding-bottom:3px;margin:18px 0 8px}
h3{font-size:12pt;margin:12px 0 5px} h2,h3,.path{break-after:avoid} .br{break-before:page} .sub{color:#475569;font-style:italic}
table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:6px 0} th,td{border:1px solid #cbd5e1;padding:4px 7px;text-align:left;vertical-align:top}
th{background:#e0f2fe} tr{break-inside:avoid} figure{margin:8px 0;break-inside:avoid;text-align:center} figcaption{font-size:9pt;color:#475569}
pre{background:#f1f5f9;border-left:3px solid #0ea5e9;padding:7px 10px;font:8.6pt/1.4 Consolas,monospace;margin:0 0 8px;white-space:pre-wrap;break-inside:avoid}
.path{font-size:8.5pt;color:#475569} code{font-family:Consolas,monospace;font-size:9pt} .math{font-family:Consolas,monospace;font-size:10pt}
.key{background:#fef3c7;padding:10px 14px;border-radius:8px}"""

PAGE.write_text(f"<!doctype html><meta charset='utf-8'><title>My project explained</title><style>{CSS}</style><body>{''.join(S)}</body>", encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT}", PAGE.as_uri()], check=True, timeout=120)
PAGE.unlink()
print(OUT, OUT.stat().st_size)
