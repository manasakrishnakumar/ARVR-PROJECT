# Code tour: what to open if someone asks "show the code"

Open the project folder in VS Code (`File > Open Folder > ARVR project`). Show these in order. About 5 minutes.

## 0. The big picture (say this first)
Camera -> pose estimation (33 body points) -> joint angle -> repetition counter -> rules + live coach -> feedback + score -> adaptive level.
Three parts: **Unity** (main app, `unity-client`), **web app** (`frontend`), **backend** (`backend`, Python FastAPI). Both apps send only joint angles to the backend.

## 1. Unity (main software): `unity-client/Assets/Scripts`
| File | What it does | Say |
|---|---|---|
| `RehabRoom.cs` | The whole screen: trainer, your figure, modes, buttons, verdict, reps, score | "This is the main scene script. Modes: trainer demo, manual slider, live from browser, on-device camera, AR camera." |
| `BlazePoseEngine.cs` | Runs the BlazePose neural network in Unity (Inference Engine) | "Pose estimation runs on the device in Unity. No cloud." |
| `OnDevicePose.cs`, `BlazeMath.cs` | Webcam frames -> body points | "Finds the person and 33 landmarks." |
| `ArOverlay.cs`, `ArMath.cs` | Draws skeleton / ghost trainer over the camera picture | "This is the AR part: graphics aligned with the live body." |
| `AnalysisClient.cs`, `SessionApi.cs` | Sends angles to the backend, saves sessions | "Talks to the backend over a local WebSocket." |
| `VrRig.cs`, `Assets/Editor/VrSetup.cs` | VR panel and controllers | "VR is implemented but not tested on a headset." |
| `Assets/Tests` | 51 automated tests | "Run in Unity: Window > General > Test Runner." |

## 2. Backend: `backend/app` (the brain)
| File | What it does |
|---|---|
| `angle_calculation/` | Joint angle from three points |
| `repetition_detection/counter.py` | State machine: rest -> moving out -> target -> returning. Counts a repetition |
| `repetition_detection/calibration.py` | Learns the user's own range in the first seconds |
| `exercise_assessment/rules.py` | Labels each repetition: acceptable, too fast, uncontrolled, not far enough, stalled |
| `exercise_assessment/coach.py` | Live cue while moving: Keep going / Correct / Slow down / Wrong: not far enough |
| `personalization/controller.py` | Adaptive difficulty: level up only after 2 good sessions; pain >= 4 no increase; >= 7 pause |
| `exercises/` | The 13 exercises as configuration (angles, levels) |
| `api/routes.py` | WebSocket `/api/ws/analysis` and REST endpoints |
| `ml/` | Dataset experiments, model comparison, calibration, latency (research only) |
| `database/` | SQLite tables: users, sessions, repetitions |

Run the tests: terminal in `backend`, then
`.venv\Scripts\python.exe -m pytest -q` (235 pass).

## 3. Web app: `frontend/src`
| File | What it does |
|---|---|
| `pages/PoseLab.tsx` | The Live session page (camera, sets, rest, End session) |
| `pages/ARMode.tsx` | AR overlay page + "Place trainer in my room" (immersive AR, Android) |
| `pages/Room3D.tsx` | 3D room |
| `components/LiveFeedback.tsx` | The big CORRECT / KEEP GOING / FIX THIS panel |
| `pose/mediapipe.ts`, `pose/angles.ts` | Browser pose estimation and angles |
| `pose/coach.ts` | Posture checks, left/right side, wrong-side warning |
| `pose/levels.ts`, `pose/score.ts` | Level locks and score |
| `pages/Dashboard.tsx`, `ProgressReport.tsx`, `PlanPage.tsx` | Progress, printable report, daily plan |
| `pages/Research.tsx` | Evaluation results |

Run the tests: terminal in `frontend`, then `npx vitest run` (129 pass).

## 4. Results and documents
- `docs/results/*.json` : every number in the report comes from these files.
- `docs/ARVR_Project_Report.docx` : the full report.
- `docs/screenshots/` : screenshots used in the report.

## Likely questions, short answers
- **Where is AI?** Pose estimation (BlazePose/MediaPipe neural networks) + an optional calibrated Random Forest opinion. Counting and feedback are transparent rules, so they can be explained.
- **Is it accurate?** Unity pose angles: mean error about 8 degrees vs about 7 for MediaPipe on recorded videos. Push-up is weak. See `docs/results/`.
- **Is it clinically validated?** No. Research prototype; no trials with patients.
- **Why a backend?** One set of counting and level rules shared by Unity and the web app.
- **Privacy?** No video is stored or uploaded; only joint-angle numbers go to a backend on your own computer.
- **How is it adaptive?** `personalization/controller.py`: conservative, with safety limits and multi-session confirmation.
