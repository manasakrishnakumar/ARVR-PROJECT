"""Builds the chapter-format M.Tech report (docs/ARVR_Thesis_Report.docx). Results are read from docs/results/*.json.
References: metadata and DOIs retrieved from the OpenAlex index on 5 December 2026; the author must still read the papers."""
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs/screenshots"
TITLE = "An AI-Driven Adaptive AR/VR Framework for Personalized Rehabilitation Using Vision-Based Human Pose Estimation"
NAVY = RGBColor(0x1A, 0x53, 0x76)
res = lambda n: json.loads((ROOT / f"docs/results/{n}.json").read_text(encoding="utf-8"))["data"]

d = Document()
s = d.sections[0]
s.page_width, s.page_height = Inches(8.27), Inches(11.69)
s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Inches(1.25), Inches(1), Inches(1), Inches(1)
n = d.styles["Normal"]; n.font.name, n.font.size = "Times New Roman", Pt(12)
n.paragraph_format.line_spacing, n.paragraph_format.space_after = 1.3, Pt(6)
for name, size in (("Heading 1", 16), ("Heading 2", 13)):
    h = d.styles[name]; h.font.name, h.font.size, h.font.color.rgb, h.font.bold = "Times New Roman", Pt(size), NAVY, True
count = {"ch": 0, "fig": 0, "tab": 0}


def P(text, center=False, size=None, bold=False, italic=False):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text); r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    return p


def B(items, style="List Bullet"):
    for i in items:
        d.add_paragraph(i, style=style)


def H1(text, number=True):
    d.add_page_break()
    if number:
        count["ch"] += 1; count["fig"] = count["tab"] = 0
        text = f"Chapter {count['ch']}: {text}"
    d.add_paragraph(text, style="Heading 1")


def H2(text):
    d.add_paragraph(text, style="Heading 2")


def T(caption, headers, rows, widths):
    count["tab"] += 1
    P(f"Table {count['ch']}.{count['tab']}: {caption}", center=True, size=10.5, bold=True)
    t = d.add_table(rows=1 + len(rows), cols=len(headers)); t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([headers] + rows):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]; c.width = Inches(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.0
            r = p.add_run(str(v)); r.font.size = Pt(9.5)
            if i == 0:
                r.bold, r.font.color.rgb = True, RGBColor(255, 255, 255)
                sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "1A5376"); c._tc.get_or_add_tcPr().append(sh)
    d.add_paragraph()


def F(path, caption, width=5.6):
    if not path.exists():
        return
    count["fig"] += 1
    d.add_picture(str(path), width=Inches(width)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    P(f"Figure {count['ch']}.{count['fig']}: {caption}", center=True, size=10.5, bold=True)


def EQ(text):
    p = P(text, center=True)
    p.runs[0].font.name = "Cambria Math"


def f2(x, k=2):
    return "n/a" if x is None else f"{x:.{k}f}"


ang, uni, cnt, cmp_, lat, sim = res("angle-accuracy"), res("unity-pose"), res("counting"), res("model-comparison"), res("latency"), res("adaptive-simulation")
video = cmp_["video (MediaPipe skeletons)"]
live, auto = video["live_shadow_model"], video["selected_by_training_only"]

# ---------- preliminary pages ----------
for _ in range(3):
    d.add_paragraph()
P(TITLE, center=True, size=18, bold=True)
P("M.Tech Project Report (draft)", center=True, size=13)
P("Submitted by: Manasa Krishnakumar", center=True)
P("Register number: ______     Guide: ______     Department and institution: ______", center=True)
P("December 2026", center=True)

H1("Abstract", number=False)
um = uni["unity_vs_mocap"]
P("Rehabilitation exercises done at home are usually unsupervised. This work presents a low-cost research prototype that uses an ordinary camera and "
  "vision-based human pose estimation to measure joint angles, count repetitions, give live feedback in augmented-reality and 3D views, and adapt difficulty "
  f"cautiously. On public recordings with motion-capture reference (REHAB24-6), the mean absolute joint-angle error was {ang['overall']['mae_deg']:.1f} degrees "
  f"for MediaPipe at full resolution and {um['mae_deg']:.1f} degrees for the on-device Unity pipeline. Calibrating to the user's own range improved repetition "
  f"counting clearly on one dataset (F1 0.90 to 0.97) and not on the other (0.89 either way). A calibrated Random Forest reached a balanced accuracy of {live['external']['balanced_accuracy']:.2f} on a different dataset, which is not enough "
  "to drive feedback; it is therefore offered only as an experimental second opinion beside transparent rules. No study with patients was done and no clinical "
  "effect is claimed.")
P("Keywords: augmented reality, virtual reality, human pose estimation, rehabilitation, exercise assessment, personalization, probability calibration.", italic=True)

H1("Contents", number=False)
p = d.add_paragraph()
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), 'TOC \\o "1-2" \\h \\z'); p._p.append(fld)

H1("Abbreviations", number=False)
T("Abbreviations", ["Short form", "Meaning"], [["AR / VR", "Augmented / virtual reality"], ["MAE", "Mean absolute error"], ["ECE", "Expected calibration error"],
  ["LOPO", "Leave-one-participant-out"], ["ROM", "Range of motion"], ["RF", "Random Forest"], ["API", "Application programming interface"]], [1.4, 4.2])

# ---------- 1 ----------
H1("Introduction")
H2("Background and motivation")
P("Exercise-based rehabilitation depends on doing movements correctly and regularly. Telerehabilitation has been studied as an alternative or complement to "
  "face-to-face physiotherapy [13], [14]. Markerless pose estimation makes it possible to observe movement with a normal camera [4], [11].")
H2("Problem statement")
P("A person exercising at home needs timely, understandable feedback and a safe progression of difficulty, without special sensors, while being told honestly "
  "how reliable the measurements are.")
H2("Objectives")
B(["Measure joint angles and count repetitions from a single ordinary camera.", "Give live, body-aligned augmented-reality guidance and a 3D / VR view.",
   "Personalize through range calibration, history and cautious adaptive difficulty.", "Evaluate accuracy on public data, including on a dataset not used for training."])
H2("Research questions")
B(["RQ1: How accurate are camera-based joint angles against motion capture?", "RQ2: Does calibration to the user's range improve repetition counting?",
   "RQ3: How well does an ML movement classifier generalize to another dataset, and can its probabilities be calibrated?",
   "RQ4: Do posture and depth features add to angle features?", "RQ5: How does the adaptive controller behave compared with fixed difficulty (in simulation)?",
   "RQ6: What processing time does each stage need on a laptop?"])
H2("Scope")
P("Thirteen exercises; a Unity application (3D room, AR camera, VR setup), a web application and a Python backend. Out of scope: diagnosis, treatment "
  "prescription, clinical validation. Whether AR with real users, a VR headset and AR phones work well in practice has not yet been tested.")

# ---------- 2 ----------
H1("Literature Review")
P("The papers below were located through the OpenAlex index. The summaries are based on their abstracts and titles and must be checked against the full "
  "texts before submission.")
T("Related work", ["Ref.", "Focus", "Relation to this project"], [
  ["[1]", "Computer-vision approaches to physical rehabilitation and assessment (review)", "Frames the need to compare movements, not only detect pose"],
  ["[2]", "Deep-learning framework for assessing rehabilitation exercises from motion data", "Learned assessment; this project uses a small calibrated model plus rules"],
  ["[3]", "Skeleton-based exercise assessment with rotation invariance", "Viewpoint sensitivity, also seen here between cameras"],
  ["[4]", "BlazePose on-device pose tracking, 33 keypoints", "Pose model used (web and Unity)"],
  ["[5]", "REHAB24-6 rehabilitation dataset with motion capture", "Reference data for accuracy and external testing"],
  ["[6]", "Pose-estimation models compared with marker-based joint angles", "Same style of validation as RQ1"],
  ["[7]", "Markerless pose estimation for upper-limb kinematics, full and partial range", "Accuracy depends on movement and range"],
  ["[8]", "AR in physiotherapy (systematic review and meta-analysis)", "Motivation for AR guidance"],
  ["[9]", "Usability assessment of AR motor rehabilitation (systematic review)", "Usability study is future work here"],
  ["[10]", "Visual cues for corrective feedback in mixed reality (survey)", "Design of ghost trainer and colour cues"],
  ["[11]", "Real-time biomechanical feedback in sport and rehabilitation (review)", "Importance of timely feedback"],
  ["[12]", "Difficulty adaptation and personalization in games (review)", "Basis for adaptive levels"],
  ["[13]", "Telerehabilitation exercise versus face-to-face physiotherapy (systematic review)", "Context for home exercise"],
  ["[14]", "Telerehabilitation in physical therapy (rapid overview)", "Context for home exercise"],
  ["[15]", "Adaptive serious games for telerehabilitation (RehaBot)", "Personalization in rehabilitation games"],
  ["[16]", "Virtual reality for upper-limb stroke rehabilitation (systematic review)", "Motivation for the VR view"],
  ["[17]", "Measuring calibration of classifiers", "Choice and caveats of ECE"]], [0.5, 2.8, 2.7])
H2("Research gap")
P("From this limited review, a working statement of the gap is: a low-cost system is needed that combines camera-based AR guidance, personal calibration and "
  "explainable, cautious adaptation, and that reports how its assessment behaves on data and cameras it was not built on, including the calibration of any "
  "machine-learning output. This is a gap this project addresses; it is not a claim that no earlier work exists. A systematic search is still required.")
H2("Intended contributions")
B(["A confidence-aware movement analysis pipeline: pose, angles, personal calibration, rules, and an abstaining calibrated classifier in shadow mode.",
   "An explainable per-exercise adaptive controller with pain limits and earned level unlocking.",
   "Body-aligned AR guidance on ordinary hardware in both a Unity and a web client."])

# ---------- 3 ----------
H1("Proposed Methodology")
H2("Pipeline")
P("Camera, pose estimation (33 landmarks), confidence filtering, joint angle, smoothing, calibration, repetition state machine, rule-based assessment "
  "(with optional ML second opinion), live cues and AR overlay, session summary, adaptive recommendation.")
F(SHOTS / "fig-architecture.png", "System architecture")
H2("Joint angle")
P("For landmarks A, B, C with B the joint, using image coordinates scaled so that x and y have the same unit (x multiplied by width over height):")
EQ("u = A − B,   v = C − B,   θ = arccos( (u · v) / (|u| |v|) )")
P("θ is a 2D image-plane angle; movement towards or away from the camera shortens limbs and biases it. A landmark with visibility below 0.5 is treated as missing.")
H2("Smoothing")
EQ("s(t) = α θ(t) + (1 − α) s(t−1),   α = 0.4")
P("A jump of more than 60 degrees is ignored unless it persists for three samples.")
H2("Personal range calibration")
P("After at least 5 s and 30 valid samples, the start and target are the 10th and 90th percentiles of the smoothed angle, ordered by the exercise direction, "
  "if they differ by at least 15 degrees. It describes what the person did, not a clinical target.")
H2("Repetition detection")
EQ("p = (θ − θ_start) / (θ_target − θ_start)")
P("A state machine moves rest → moving out (p ≥ 0.15) → target (p ≥ f, where f = 0.60, 0.75, 0.90 for levels 1 to 3) → returning (p < f − h) → rest. "
  "h is a hysteresis band. Excursions shorter than 0.4 s are noise; an attempt is abandoned after 2 s without a valid angle.")
H2("Features")
P("Per repetition: peak progress, range of motion divided by the exercise span, duration, peak and mean angular speed |Δθ/Δt|, extra direction reversals, "
  "reliability (share of frames with a valid angle); posture features such as torso tilt change, shoulder asymmetry, elbow bend, knee alignment, head tilt, "
  "heel lift and depth-based cues. Angular acceleration is not used.")
H2("Machine-learning opinion and calibration")
P("A Random Forest estimates P(incorrect). Probabilities are calibrated with Platt scaling or isotonic regression fitted on out-of-participant predictions from "
  "the training data. Quality of probabilities is measured with the Brier score and expected calibration error:")
EQ("Brier = (1/N) Σ (p_i − y_i)²,      ECE = Σ_b (n_b / N) | mean(p)_b − mean(y)_b |")
P("The opinion is “unsure” when 0.35 ≤ p ≤ 0.65 or tracking is unreliable. It never changes counting, scores or difficulty.")
H2("Adaptive difficulty")
P("A session is classified from quality q (mean score of reliable repetitions), error rate e, completion c (counted over planned repetitions, all sets) and "
  "range spread σ. Good: q ≥ 0.85, e ≤ 0.2, c ≥ 1, σ ≤ 0.15. Poor: q < 0.5 or e > 0.5. Severe: q < 0.3 or e ≥ 0.8. Two consecutive good sessions raise the level "
  "by one; two poor ones lower it; fewer than 5 reliable repetitions or less than 80% reliability changes nothing. Pain of 4 or more blocks an increase and 7 "
  "or more suggests a pause. A level can be chosen only after it has been earned.")
H2("AR alignment")
P("The mirrored camera picture is fitted into the display keeping its shape. The see-through trainer is translated and scaled so that its shoulder centre "
  "S_t and torso length match the user's:")
EQ("g_i = S_u + (t_i − S_t) · |H_u − S_u| / |H_t − S_t|")
P("with H the hip centre. This is screen-space AR guided by pose estimation; no surface or plane tracking is used.")

# ---------- 4 ----------
H1("System Design and Implementation")
T("Technology stack", ["Part", "Technologies"], [
  ["Unity application", "Unity 6, C#, Inference Engine with BlazePose, OpenXR, IMGUI"], ["Web application", "React, TypeScript, Vite, MediaPipe Tasks, three.js, Recharts"],
  ["Backend", "Python, FastAPI, WebSocket, SQLite / SQLAlchemy, scikit-learn"], ["Deployment", "Docker, nginx, Git"]], [1.6, 4.4])
P("Modules: pose (client), angle calculation, repetition detection and calibration, rule-based assessment, live coach, adaptive controller, session store, "
  "and research evaluation scripts. Both clients read the same exercise definitions from the backend.")
H2("User interface")
P("Exercise demonstrations, sets and rest timers, a large live verdict with one suggestion, score and stars, progress report, range tracker, left and right "
  "comparison, daily plan, and AR and 3D views.")
F(SHOTS / "unity-room.png", "Unity room in Play mode with the trainer demonstration (synthetic movement)", 5.4)
F(SHOTS / "ar-overlay.jpg", "Web AR overlay (synthetic demonstration, not a real person)", 4.6)
H2("Privacy and safety")
P("Video is processed on the device and not stored. By default only joint angles are sent to the local backend. If the user switches on the ML second "
  "opinion, body landmarks are also sent to that local backend, held in memory and not stored; the pose relay to Unity and the research recording page also "
  "send landmarks. Accounts, session history and self-reported pain are stored locally and can be exported or deleted. This is not a medical device.")

# ---------- 5 ----------
H1("Experimental Setup")
T("Datasets", ["Dataset", "Use", "Notes"], [
  ["REHAB26-ViewAngles", "Training, leave-one-participant-out", "5 healthy volunteers, MediaPipe skeletons, CC BY-NC 4.0"],
  ["REHAB24-6", "Angle accuracy; external test", "RGB video with motion capture, CC BY-NC 4.0"]], [1.7, 1.9, 2.4])
P("Splits are by participant. Models, calibrators and thresholds are chosen from training participants only. Confidence intervals resample participants or "
  "recordings. Important limits: the external test set had been examined in earlier experiments of this project, so results are not blind; the start and target "
  "angles of the four newest exercises were taken from REHAB24-6 motion capture and affect only their exercise definitions, not the classifier results "
  "(shoulder abduction and sit-to-stand). Hardware: one Windows laptop, CPU.")

# ---------- 6 ----------
H1("Results and Discussion")
H2("RQ1: joint-angle accuracy")
o = ang["overall"]
T("Angle error against motion capture", ["Pipeline", "Frames", "MAE (°)", "RMSE (°)", "r"], [
  ["MediaPipe, full resolution", f"{o['n']:,}", f2(o["mae_deg"]), f2(o["rmse_deg"]), f2(o["pearson_r"], 3)],
  ["Unity BlazePose, 640 px", f"{um['n']:,}", f2(um["mae_deg"]), f2(um["rmse_deg"]), f2(um["pearson_r"], 3)],
  ["MediaPipe on the same frames as Unity", f"{uni['mediapipe_vs_mocap_same_frames']['n']:,}", f2(uni["mediapipe_vs_mocap_same_frames"]["mae_deg"]), f2(uni["mediapipe_vs_mocap_same_frames"]["rmse_deg"]), f2(uni["mediapipe_vs_mocap_same_frames"]["pearson_r"], 3)]],
  [2.5, 0.9, 0.8, 0.9, 0.6])
T("Exercise validation matrix (Unity pipeline)", ["Exercise", "MAE (°)", "Status"],
  [[k.replace("_", " "), f2(v["unity"]["mae_deg"], 1), "poor: experimental only" if k == "push_up" else ("joint-level check" if "lunge)" in k else "direct reference")] for k, v in uni["by_exercise"].items()]
  + [["knee flexion, elbow flexion, shoulder flexion", "-", "same joint triple as a tested movement only"], ["seated knee extension, shoulder extension", "-", "not validated with motion capture"]], [2.8, 0.9, 2.3])
H2("RQ2: repetition counting")
rows = []
for ds, v in cnt.items():
    for mode, m in v.items():
        rows.append([ds, "own range" if mode == "auto" else "fixed", f2(m["f1"]), f2(m["mean_absolute_count_error"]), f2(m["exact_count_fraction"])])
T("Counting against labelled repetitions", ["Data", "Thresholds", "F1", "Count error", "Exact sets"], rows, [2.5, 1.0, 0.7, 0.9, 0.9])
P("Calibration to the own range helps clearly on REHAB26. On the REHAB24-6 motion-capture joints it leaves F1 unchanged and lowers the share of exactly counted sets, so the benefit is not general.")
H2("RQ3 and RQ4: classification, features, generalization and calibration")
best = {}
for r in video["results"]:
    if r["calibration"] == "none":
        best[(r["features"], r["model"])] = r
T("Models and feature sets (train REHAB26, test REHAB24-6 video), uncalibrated", ["Features", "Model", "Train LOPO bal. acc.", "Test bal. acc.", "Test AUC", "ECE"],
  [[k[0].replace("_", " "), k[1].replace("_", " "), f2(r["train_lopo"]["balanced_accuracy"]), f2(r["external"]["balanced_accuracy"]), f2(r["external"]["roc_auc"]), f2(r["external"]["ece"])] for k, r in best.items()],
  [1.6, 1.4, 0.9, 0.8, 0.6, 0.6])
rows = []
for r in video["results"]:
    if r["model"] == "random_forest" and r["features"] == "angle_plus_posture_full":
        e = r["external"]
        rows.append([r["calibration"], f2(e["balanced_accuracy"], 3), f2(e["brier"], 3), f2(e["ece"], 3), f2(e["share_with_an_opinion"]), f2(e["balanced_accuracy_when_it_has_an_opinion"])])
T("Calibration of the Random Forest (external test)", ["Calibration", "Bal. acc.", "Brier", "ECE", "Share with opinion", "Bal. acc. then"], rows, [1.1, 0.9, 0.8, 0.8, 1.1, 0.9])
P(f"Posture and depth features help on both datasets. Choosing purely by training cross-validation would have picked {auto['model'].replace('_', ' ')} "
  f"(training {auto['train_lopo']['balanced_accuracy']:.2f}), which fell to {auto['external']['balanced_accuracy']:.2f} on the other dataset: with five training "
  f"participants, cross-validation does not predict transfer. The live second opinion keeps the Random Forest fixed earlier in the project "
  f"({live['external']['balanced_accuracy']:.2f}). Calibration cut its ECE substantially, but it then gives an opinion on only "
  f"{live['external']['share_with_an_opinion'] * 100:.0f}% of repetitions. Feedback therefore remains rule-based. The web app uses the lite pose model while "
  "the training skeletons came from the full model, a further unmeasured source of error for the live opinion.")
H2("RQ5: adaptive controller (simulation only)")
rows = []
for model, v in sim.get("models", {}).items():
    a = v["policies"]["adaptive"]; b = v["policies"][v["best_fixed_by_mismatch"]]
    diff = v["adaptive_minus_best_fixed_mismatch_share"]
    rows.append([model, f2(a["mismatch_share"]), f"{f2(b['mismatch_share'])} ({v['best_fixed_by_mismatch']})", f"{diff['mean']:+.2f} [{diff['ci95'][0]:+.2f}, {diff['ci95'][1]:+.2f}]"])
if rows:
    T("Share of sessions at a badly matched level", ["Simulated user", "Adaptive", "Best fixed level", "Difference [95% CI]"], rows, [1.3, 0.9, 1.8, 1.9])
P("Simulated users have an ability a in [0, 1]; a repetition at level L is acceptable with probability sigmoid(10 (a − d_L)), d = 0.35, 0.55, 0.75. A session "
  "is mismatched when that probability is below 0.5 (too hard) or above 0.95 below the top level (too easy). Outcomes follow from these made-up assumptions "
  "and say nothing about real people. Sensitivity analysis and further user types remain to be done.")
H2("RQ6: processing time")
T("Processing time per stage (this laptop)", ["Stage", "Median ms", "Mean ms", "95th", "99th"],
  [[k, f2(v["median_ms"]), f2(v["mean_ms"]), f2(v["p95_ms"]), f2(v["p99_ms"])] for k, v in lat.items()], [3.2, 0.8, 0.7, 0.6, 0.6])
P("These are not end-to-end camera-to-screen figures. The web page now records frame rate, pose time and frame-to-feedback time during a real camera session "
  "(Speed check); those measurements have not yet been taken.")
H2("What has not been evaluated")
P("A real person exercising with the live webcam, AR overlay alignment error, tracking loss and recovery, lighting and distance variation, VR headset and "
  "AR phone use, posture warnings on people, and usability. No user study was conducted.")

# ---------- 7, 8 ----------
H1("Limitations and Future Scope")
B(["Single camera, 2D angles; depth movement and viewpoint cause error.", "Few participants, healthy volunteers performing deliberate errors.",
   "ML generalization is weak; push-up measurement is poor; two exercises lack any reference.", "Targets and thresholds are illustrative and need professional review.",
   "Future: real-user evaluation, AR alignment measurement, systematic literature review, more training participants, clinician-set targets."])
H1("Conclusion")
P("A working low-cost framework was built that sees, measures, counts, guides and adapts, in Unity and on the web. Angle accuracy and counting are useful for "
  "coarse range and repetitions. Machine-learning judgement of movement quality does not yet transfer well enough to be trusted, so it is shown only as a "
  "clearly labelled second opinion. Clinical effectiveness has not been studied.")

H1("References", number=False)
REFS = [
 'B. Debnath, M. O\'Brien, M. Yamaguchi et al., "A review of computer vision-based approaches for physical rehabilitation and assessment," Multimedia Systems, 2021. doi: 10.1007/s00530-021-00815-4',
 'Y. Liao, A. Vakanski, M. Xian, "A deep learning framework for assessing physical rehabilitation exercises," IEEE Trans. Neural Syst. Rehabil. Eng., 2020. doi: 10.1109/tnsre.2020.2966249',
 'K. Zheng, J. Y. Wu, J. Zhang et al., "A skeleton-based rehabilitation exercise assessment system with rotation invariance," IEEE Trans. Neural Syst. Rehabil. Eng., 2023. doi: 10.1109/tnsre.2023.3282675',
 'V. Bazarevsky, I. Grishchenko, K. Raveendran et al., "BlazePose: On-device real-time body pose tracking," arXiv, 2020. doi: 10.48550/arxiv.2006.10204',
 'A. Černek, J. Sedmidubský, P. Budíková, "REHAB24-6: Physical therapy dataset for analyzing pose estimation methods," Lecture Notes in Computer Science, 2024. doi: 10.1007/978-3-031-75823-2_2',
 'R. I. Hamilton, Z. Glavcheva-Laleva, M. I. H. Milon et al., "Comparison of computational pose estimation models for joint angles with 3D motion capture," J. Bodywork and Movement Therapies, 2024. doi: 10.1016/j.jbmt.2024.04.033',
 'C. Francia, L. Donno, F. Motta et al., "Accuracy and reliability of markerless human pose estimation for upper limb kinematic analysis across full and partial range of motion tasks," Applied Sciences, 2026. doi: 10.3390/app16031202',
 'M. J. Viñolo-Gil, G. González-Medina, D. Lucena-Antón et al., "Augmented reality in physical therapy: Systematic review and meta-analysis," JMIR Serious Games, 2021. doi: 10.2196/30985',
 'V. C. Cavalcanti, M. I. de Santana, A. E. F. Da Gama et al., "Usability assessments for augmented reality motor rehabilitation solutions: A systematic review," Int. J. Computer Games Technology, 2018. doi: 10.1155/2018/5387896',
 'F. Diller, G. Scheuermann, A. Wiebel, "Visual cue based corrective feedback for motor skill training in mixed reality: A survey," IEEE Trans. Vis. Comput. Graphics, 2022. doi: 10.1109/tvcg.2022.3227999',
 'M. Hribernik, A. Umek, S. Tomažič et al., "Review of real-time biomechanical feedback systems in sport and rehabilitation," Sensors, 2022. doi: 10.3390/s22083006',
 'P. D. Paraschos, D. E. Koulouriotis, "Game difficulty adaptation and experience personalization: A literature review," Int. J. Human-Computer Interaction, 2022. doi: 10.1080/10447318.2021.2020008',
 'M.-T. Muñoz-Tomás, M. Burillo-Lafuente, A. Vicente-Parra et al., "Telerehabilitation as a therapeutic exercise tool versus face-to-face physiotherapy: A systematic review," Int. J. Environ. Res. Public Health, 2023. doi: 10.3390/ijerph20054358',
 'P. Serón, M. J. Oliveros, R. E. Gutiérrez-Arias et al., "Effectiveness of telerehabilitation in physical therapy: A rapid overview," Physical Therapy, 2021. doi: 10.1093/ptj/pzab053',
 'I. Afyouni, A. Murad, A. Einea, "Adaptive rehabilitation bots in serious games," Sensors, 2020. doi: 10.3390/s20247037',
 'M. Soleimani, M. Ghazisaeedi, S. Heydari, "The efficacy of virtual reality for upper limb rehabilitation in stroke patients: A systematic review and meta-analysis," BMC Med. Inform. Decis. Mak., 2024. doi: 10.1186/s12911-024-02534-y',
 'J. Nixon, M. W. Dusenberry, G. Jerfel et al., "Measuring calibration in deep learning," arXiv, 2019. doi: 10.48550/arxiv.1904.01685',
 'REHAB26-ViewAngles dataset, Zenodo record 23018128, CC BY-NC 4.0.',
]
for i, ref in enumerate(REFS, 1):
    P(f"[{i}] {ref}", size=10.5)

H1("Appendix A: Manual webcam test protocol (to be carried out)", number=False)
count["ch"], count["tab"] = "A", 0
P("For each tested exercise record yes / no and a screenshot. Obtain consent from anyone filmed; stop if there is discomfort.")
T("Test record", ["Check", "Result", "Notes"], [[c, "", ""] for c in (
  "Camera opens and person is detected", "Skeleton follows the body", "See-through trainer stays aligned", "Angle changes plausibly", "Repetitions counted (done / counted)",
  "Too-fast and short-range cues appear", "Tracking-loss message and recovery", "Session saved and shown on dashboard", "Level suggestion shown",
  "Speed check: frames/s and frame-to-feedback ms", "Dim light / far / near / side view", "Camera light goes off after End session")], [3.2, 0.9, 1.9])
H1("Appendix B: Pilot study protocol (proposal, not conducted)", number=False)
B(["Objective: feasibility and usability of AR guidance with and without adaptation.", "Participants: 12 to 15 healthy adults; exclude current injury or advice to avoid exercise.",
   "Institutional ethics approval and written informed consent before recruitment; withdrawal at any time.", "Design: within-subject, two conditions in counterbalanced order, three exercises, level 1.",
   "Measures: completion, flagged repetitions, count error against a human observer, feedback delay, System Usability Scale, comments.",
   "Stop on pain, dizziness or discomfort. Store only anonymised measures.", "Analysis: paired differences with 95% confidence intervals and effect sizes; no clinical conclusions."])

out = ROOT / "docs/ARVR_Thesis_Report.docx"
d.core_properties.title = TITLE
d.save(out)
print("saved", out)
