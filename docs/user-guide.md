# User guide

ARVR is a **research prototype, not a medical device**. It cannot tell whether an exercise is safe for you. Follow your qualified rehabilitation professional's guidance, and stop if you feel discomfort.

## Try it without an account (guest mode)
1. Open **Exercises** and pick one, or go straight to **Live session**.
2. Press **Synthetic demo** to see how it works with no camera (a drawn figure; only elbow flexion moves), or **Start camera** and allow camera access.
3. Stand where your whole body (or at least the exercising limb and the joints around it) is visible, in good light, 1.5 to 3 metres from the camera. Face the camera for arm exercises; stand side-on for squats and sit-to-stand.
4. Move. The page shows the skeleton, the current phase, repetitions against the target, the joint angle, and one short tip after each repetition. Turn on **Audio feedback** for spoken tips.
5. Leave **Calibrate to my range** ticked (default): for the first 5 seconds or so do 2 or 3 slow, comfortable repetitions; the app measures the range you actually move in and counts relative to it (it describes what you did, not a medical target). Repetitions done while calibrating are still counted.
6. Press **Stop and save**: you get a summary and a suggested level for next time. Below it, a **pain check-in** (0 to 10, optional note): if you report 4 or more the level is not raised, and 7 or more suggests stopping and talking to your professional. Guest and demo sessions are **not saved**; the suggestion uses that session alone.

## With an account
Create one on **Sign in** (a username and a password you use nowhere else; no medical details). Your sessions and suggestions are saved on this computer. The **Live session** page then pre-selects the level suggested after your last session; you may choose another level, and **Reset to default level** is always available.

## Using a phone (optional)
On the same Wi-Fi, set up local HTTPS (`docs/installation.md`), open `https://<computer's IP>:5173` (or `:8443` with Docker) on the phone, accept the certificate warning, and use the **AR overlay** page with the back camera propped up. This has not been tested on a phone yet; please note what you observe.

## Unity client (optional)
A Unity desktop client shows the same room with all exercises; see `unity-client/README.md`. For live webcam pose in Unity, open the web **3D room**, tick **Share live pose**, start the camera, and enter the room code in Unity.

## Exercises
Nine illustrative exercises: elbow flexion, shoulder abduction, shoulder flexion, shoulder extension, knee flexion, sit-to-stand, hip abduction (standing, face the camera), hip flexion (standing march, side-on) and seated knee extension (side-on). The ranges are placeholders, not prescriptions. The synthetic demo can play any of them.

## Display options
The **A+** and **Contrast** buttons in the top bar give larger text and a high-contrast theme (remembered in this browser only). Every control works from the keyboard.

## Interactive touches
- **Try it** (home page): drag the figure's arms or use the slider; a repetition counts after you reach 90 degrees and come back below 20. It is a toy to show the idea (no camera, nothing sent); reach 5 for a confetti burst.
- **Ctrl + K** (or **/**) opens a page switcher: type, arrow keys, Enter.
- **Theme button** (top bar): cycles automatic, light, dark (remembered in this browser).
- **Dashboard**: a 7-day strip, a day-streak flame and fun milestones, all computed from your own saved sessions; they say nothing about health. The session summary shows confetti only for a real session that hit its target with a score of 0.8 or more.
- All motion is switched off if your system asks for reduced motion.

## What the suggestions mean
After each real session the app judges only the repetitions it could measure reliably: good (steady, complete, few flagged), moderate, poor, or very poor. It raises the level by one step only after **two good sessions in a row** at the same level, lowers it only after **two poor sessions in a row**, suggests a break after a very difficult session, and never raises the level when it could not measure you reliably. Every suggestion lists its reasons. It is a suggestion, not a prescription. Details: `docs/adaptive-controller.md`.

## Pages
| Page | What it is for |
|---|---|
| Home | overview and the safety statement |
| Exercises | the library: illustrative range diagrams, levels, what the system can notice |
| Live session | the exercise session described above |
| Pose analysis | check your camera setup: skeleton, per-landmark confidence, joint-angle trace, frame rate, detection rate. Nothing is recorded |
| 3D room | desktop 3D view with a virtual trainer beside an avatar that mirrors you; same counting and suggestions; voice cues; optional **Share live pose** to the Unity client; an experimental **Enter VR** button appears only if your browser reports a VR headset (untested) |
| AR overlay | the main AR mode: guidance drawn over your live camera picture. A translucent **ghost trainer** to match, a green/amber/red dot on the exercising joint, a **setup hint** (step back, step closer, face the camera), a progress bar, a big "Good / Slower / Go further" flash after each repetition, optional **voice cues**, front or back camera, and **Full screen** (works on a phone propped up in front of you). A camera overlay, **not** immersive headset AR |
| Dashboard | (signed in) a last-7-days activity line, totals, score and flagged share, difficulty history, movement range, repetitions, issue categories, session table, CSV export, filters |
| Session summary | one session in detail, including every repetition, the reasons for the suggestion, your pain report, and **Print or save as PDF** (a one-page report you can show your rehabilitation professional) |
| Research | the project's own evaluation results, with caveats |
| Record data | (research) record landmark numbers of yourself or consenting volunteers; see below |
| Settings & privacy | privacy notice, profile, spoken-feedback default, CSV download, **backup and restore (JSON)**, reset level, delete everything |

## Privacy in one paragraph
Pose estimation runs in your browser. Video is not uploaded, not stored, and the camera is switched off when you stop. The backend, running on your own computer, receives only joint-angle numbers. Signed-in users' sessions, repetitions and suggestions are stored in a local database; **Settings & privacy** can download or permanently delete them. No external service is used.

## Manual test protocol for the real webcam (not automated: needs a camera)
Automated tests cannot cover your camera, lighting or body, so run this checklist once on your laptop and note the results:
1. `/analysis`, **Start camera**: permission prompt appears; after allowing, skeleton follows you; note frames/s (aim for 10+) and "person found" (aim for 95%+). Unplug or cover the camera: a clear message appears and nothing crashes.
2. Stand out of view, then step back in: "no person detected" then tracking resumes.
3. `/session`, elbow flexion, level 1, camera: do 6 slow, full repetitions. Expect 5+ counted, "Acceptable" for good ones, a tip per repetition, and a summary after **Stop and save**. Then do 3 very small movements: expect "range short" or "not enough data", never "acceptable".
4. Repeat with squats side-on and with shoulder abduction facing the camera. Note any exercise where counting is off: the illustrative ranges may not match your range (see `docs/limitations-and-safety.md`, "Calibration").
5. Sign in, complete two good real sessions in a row at level 1: the second summary should suggest level 2. Check the Dashboard shows both.
Record what you observe; this is the evidence the live camera path works for your setup.

## Recording your own research data (optional)
1. Open **Record data**. Read the notice, tick consent (for yourself or people who agreed; follow your institution's rules for studies).
2. Enter a participant **code** (for example P01, never a name), the exercise, the side, and what is being done on purpose: correctly, or with a specific error.
3. **Start camera**, then **Record**, do 5 to 10 repetitions, **Stop recording**. Repeat for correct and incorrect takes. Press **Download** for each take. Only landmark numbers and timestamps are saved; no video.
4. Put the files in `datasets/own/` (git-ignored) and run (from `backend`):
   ```powershell
   .\.venv\Scripts\python -m app.ml.cli import-own            # writes datasets\own\reps.csv (take-level labels)
   .\.venv\Scripts\python -m app.ml.cli external --train ..\datasets\external\rehab26\reps.csv --test ..\datasets\own\reps.csv --report ..\datasets\own\report.md
   ```
   This tests a model trained on the public data against recordings from your own camera setup, which is the evidence closest to how the app is really used. Take-level labels assume every repetition in a take was done as intended.


## Live coach, sides and posture (30 November 2026)

- While you move, a coloured bar says **Keep going / A little further** (amber), **Correct! Hold it** (green), **Slow down** (red) or **I can't see you clearly** (grey). It judges range, speed and visibility only.
- **Side:** choose Left or Right before starting (web: Side list; Unity: Left/Right buttons).
- **Back lean:** on exercises where the trunk should stay upright, a lean of more than 20 degrees shows "Keep your back upright." It is a simple 2D estimate: leaning towards or away from the camera is not seen.
- **Push-up:** the app shows a caution because camera measurement was inaccurate in testing.
- **Voice:** web has voice cues; Unity has a "Voice cues" switch (Windows speech).
- **One-click start:** double-click `start-demo.bat` in the project folder, then press Play in Unity.


## Sets, timers, demonstrations and ending a session (1 December 2026)

- **How to do it:** before you start, an animated figure shows the chosen exercise (yellow = the side that moves), with where to stand and the steps. The Exercises page has a **Show me how** button on every exercise. In Unity the yellow trainer demonstrates it. The figures are drawn illustrations, not recorded or clinically approved movements.
- **Sets and rest:** choose 1-3 sets and 15, 30 or 60 seconds of rest (web: Live session page; Unity: all modes except Live from browser). The flow is 3-second countdown, set, rest, countdown, next set, then it ends and saves by itself. Session time and hold time are shown.
- **End session:** the red button ends and saves at any moment; a "Session finished" message shows repetitions and time.
- The difficulty suggestion compares your repetitions with **all planned sets**, so stopping early is not counted as completing the session.
- **Unity one-click demo:** menu **ARVR > Play demo** (backend must be running).

## Immersive AR (web)

On the **AR overlay** page, **Place trainer in my room** puts a life-size demonstration trainer 2 metres ahead in your real room. It needs a device and browser with WebXR immersive AR (an ARCore-capable Android phone with Chrome) opening the app over **HTTPS** (see `docs/installation.md`, HTTPS). Laptops do not support it. Body tracking, counting and coaching are not available inside this mode. **Not tested on any AR device.**


## Is it right? Live feedback and level locks (1 December 2026)

- While you move, a large panel says **CORRECT**, **KEEP GOING**, **FIX THIS** or **CAN'T SEE YOU**, with one suggestion, a bar showing how far you are towards the target, whether the last repetition was correct and why not, and a count of correct and needs-work repetitions. The video border (web) or your figure and AR skeleton (Unity) take the same colour.
- **Levels:** only level 1 is open at first. A level opens after the level below is done **correctly twice with the camera**: all planned repetitions, good form, enough reliably tracked repetitions and no pain of 4 or more. Demo and slider sessions do not count. Signed-in users' locks are kept by the server; guests' and Unity's are kept on that computer.
- "Correct" means range, speed and visibility (plus the back-lean check). It is not a physiotherapist's judgement of form.


## Score, progress report, range tracker and plan (2 December 2026)

- **Score and stars:** correct repetitions earn 10 points (+2 when correct in a row), other counted ones 5. Stars: 90% correct = 3, 60% = 2, at least one = 1. It is a game, not a health measure.
- **Progress report** (signed in): Dashboard > **Progress report (PDF)** > **Save as PDF / print**. Camera sessions only.
- **Range of motion and left/right comparison:** in the report; do the same exercise on both sides, filmed the same way, to compare.
- **My plan:** choose exercises, side, level and sets for each day; they are ticked after a camera session. The daily reminder works only while the app is open.


## Using your VR headset (written 2 December 2026, NOT yet tried on a headset)

**Unity (headset connected to this PC: Meta Quest with Link / Air Link, or SteamVR, or Windows Mixed Reality)**
1. Connect the headset and make its software the active OpenXR runtime (Meta Quest Link app: Settings > General > OpenXR runtime; SteamVR: Settings > OpenXR).
2. Start the backend (`start-demo.bat`). Open `unity-client`, then menu **ARVR > Enable VR (headset on this PC)** (once).
3. Open the `RehabRoom` scene and press **Play**. Put on the headset: you stand facing the two figures with a panel above them.
4. Controls: **right trigger or A** start / end; **B** next exercise; **left trigger or X** switch side.
5. Body tracking still needs the webcam on the PC; a headset does not track your legs. For a VR demonstration use **Trainer demo**.
6. **ARVR > Disable VR** returns to desktop only.

**Web 3D room**
- With a PC headset, open http://localhost:5173/room in Chrome or Edge and press **Enter VR**.
- From a standalone headset's own browser the laptop must be reached over **HTTPS** (see `docs/installation.md`).
- Controls: **trigger** start / end the demo; **grip** next exercise.

A standalone Quest app (without a PC) is not built; it needs Unity's Android Build Support.


## Experimental ML second opinion and Speed check (web Live session, 5 December 2026)

- Tick **Experimental ML second opinion (camera)** before **Start camera**. After a repetition of shoulder abduction or sit-to-stand a second line says likely correct, possibly incorrect or unsure. It **never** changes counting, score or level. Body points go only to the backend on this computer and are not stored. Build the local model once: `python -m app.ml.model_compare <project folder>` (from `backend`, needs the datasets).
- **Speed check** (below the session) shows frames per second, pose time and time from frame to feedback; **Download measurements** saves them. Use a real camera session for the report.
