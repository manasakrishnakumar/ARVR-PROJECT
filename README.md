# ARVR — An AI-Driven Adaptive AR/VR Framework for Personalized Rehabilitation Using Vision-Based Human Pose Estimation

Research prototype. **Not a medical device; not clinically validated.** Follow guidance from your qualified rehabilitation professional. Runs locally; no video is uploaded or stored by default.


**Main application: the Unity 6 3D rehabilitation room (`unity-client/`).** The web app is its companion (camera and pose estimation in the browser, accounts, dashboard, research pages) and also works on its own. Both use the same backend. Blender is not used; 3D objects are created in Unity code.

## One-click start

Double-click `start-demo.bat` (starts the backend, the web app and the browser), then open `unity-client` in Unity and press Play.

## Backend quick start (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
.\.venv\Scripts\python -m pytest -q
```
Database (SQLite) is created automatically on startup. Exercise definitions live in `backend/app/exercises/definitions/*.json` (illustrative targets only).

See `docs/implementation-status.md` for progress.

## Frontend quick start
```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1   # http://127.0.0.1:5173 (start the backend first)
npm run build
```

## Pages
`/` landing · `/exercises` library · `/session` live camera session (or synthetic demo) · `/room` 3D room · `/ar` AR camera overlay · `/analysis` pose analysis · `/collect` record data · `/sessions/:id` session summary · `/dashboard` progress charts and CSV export (signed-in) · `/research` evaluation results · `/settings` privacy, profile, data export/deletion · `/account` sign in / create account. Guest mode works without an account but saves nothing.

## Useful commands (from `backend`, PowerShell)
```powershell
.\.venv\Scripts\python -m pytest -q                                   # all backend tests
.\.venv\Scripts\python -m app.ml.cli generate                         # SYNTHETIC sample dataset
..\scripts\train_model.ps1                                            # train + evaluate on the synthetic sample
.\.venv\Scripts\python -m app.ml.cli lopo --data <reps.csv> --json ..\docs\results\x.json   # leave-one-participant-out
```
Real research datasets (REHAB26, REHAB24-6; CC BY-NC 4.0) are not included: see `docs/dataset-documentation.md` for how they were obtained and imported. Results: `docs/results/`. Progress and honest limitations: `docs/implementation-status.md`, `docs/adaptive-controller.md`, `docs/model-card.md`.

## Documentation
[Architecture](docs/architecture.md) · [Installation](docs/installation.md) (or run `scripts\setup.ps1`) · [User guide and manual webcam test](docs/user-guide.md) · [Research methodology and contribution](docs/research-methodology.md) · [API reference](docs/api-documentation.md) · [Limitations and safety](docs/limitations-and-safety.md) · [Adaptive controller](docs/adaptive-controller.md) · [Datasets](docs/dataset-documentation.md) · [Model card](docs/model-card.md) · [Thesis outline](docs/thesis-outline.md) · [Implementation status](docs/implementation-status.md)

## Latest additions
AR camera-overlay upgrades (ghost trainer, joint colours, setup hints, voice cues, front/back camera, full screen), pain check-in that makes suggestions more cautious, large-text and high-contrast display, backup/restore and weekly summary, printable session report, nine exercises, experimental web "Enter VR" (untested without a headset), general API rate limiting, Docker (verified) and local HTTPS for phone use (`docs/installation.md`). Results for the thesis: `docs/results/SUMMARY.md`. Honest status of everything: `docs/implementation-status.md`. About 290 automated tests (215 backend, 72 frontend, 15 Unity).

What is left (needs you, other people or hardware): `docs/remaining-work.md`.

Full project report (Word, with real screenshots of every page): `docs/ARVR_Project_Report.docx`; rebuild with `python scripts/make_report_figures.py` and `python scripts/build_report.py` (needs python-docx, matplotlib and the style-template .docx path in the script header).
