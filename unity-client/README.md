# Unity client (the primary application)

The main application of the ARVR project: a Unity 6 (6000.6.7f1) 3D rehabilitation room for the ARVR backend (the web app is its companion: camera, pose estimation, accounts, dashboard, research): a 3D room, a virtual trainer, an avatar for you, and a live HUD. It uses the **same backend and exercise data** as the web app, so counting, quality assessment, calibration and the adaptive suggestion are identical. No headset is needed.

Research prototype, not a medical device.

## What it does
- **All exercises**: the list comes from `GET /api/exercises` (falls back to elbow flexion if the backend is down). A virtual trainer (amber) loops the illustrative movement; you (teal) are the second figure.
- **Three angle sources**
  - *Trainer demo*: a synthetic sweep, sent to the backend as a **demo session** (never saved to a history).
  - *Manual slider*: you set the movement.
  - *Live from browser*: the web app's **3D room** page publishes your real webcam pose (numbers only, no video) to a room code on the local backend; Unity joins that room and mirrors you. Pose estimation and counting stay in the browser.
  - *On-device camera* (new, optional): the webcam is read inside Unity and **MediaPipe BlazePose** (ONNX, Apache-2.0, in `Assets/Resources/blazepose/`: a person detector plus a landmark model with tracking) runs in Unity's **Inference Engine** (the package formerly called Sentis, `com.unity.ai.inference`). It gives all 33 landmarks **with depth (z) and heel/foot points**, the same layout as the browser path; the joint angle is computed in Unity and streamed to the same backend counter and adaptive controller. No browser needed. **Validated on recorded video only** (REHAB24-6, 81 recording-and-exercise combinations, 66,000 frames at 640 px, person found 99.99%; re-measured 30 Nov 2026 with the current detector): angle error 8.0° vs motion capture (95% CI 7.4-8.6) against 6.9° (6.4-7.4) for Python MediaPipe on the same frames, so about 1.1° worse; clearly worse on sit-to-stand, lunge and arm raise, close on squat, hip abduction and shoulder abduction. **Push-up is poor for both** (about 20° error, few usable frames). Seated knee extension and shoulder extension have no matching reference. See `docs/results/unity-pose.json`. A live webcam run in Unity is not validated. About 30-40 ms per frame on the CPU (batch, no GPU).
- **Calibration** ("Calibrate to my range", on by default): the backend measures the range you actually move in during the first seconds and counts relative to it; no repetitions are lost.
- After **Stop and save**: the adaptive suggestion with reasons and the safety note.
- **HUD**: big repetition counter, phase pill (grey rest, amber moving, green at target), progress bar, angle, feedback, status. The exercising joint is enlarged and coloured by phase; figures have a torso block; the room has a floor grid and lights.
- The room keeps running if the backend is unreachable, and says so.
- **Blender is not used**: all 3D objects are created in code from Unity primitives. A Blender-modelled character (FBX) could replace the primitives later.

## What it does not do
- Pose estimation can now also run inside Unity (On-device camera, above); it is validated on recorded video only and is slightly less accurate than the browser MediaPipe path, which stays the main one.
- No accounts or charts (use the web app).
- **VR is prepared but NOT tested**: the OpenXR packages are installed and the HUD reports XR status, but XR is switched off and no headset has been used. See *Enabling VR* below.

## Run it
1. Install Unity Hub and Editor **6000.6.7f1**; sign in and activate the free Personal licence in the Hub.
2. Open the `unity-client` folder as a project (Hub: Add > Add project from disk). If Hub does not accept it, open it from a terminal: `"C:\Program Files\Unity\Hub\Editor\6000.6.7f1\Editor\Unity.exe" -projectPath "<path to unity-client>"`.
3. Open `Assets/Scenes/RehabRoom.unity` (menu **ARVR > Create room scene** rebuilds it).
4. Start the backend (`docs/installation.md`), press **Play**, pick an exercise and a source, click **Start**.
5. For *Live from browser*: in the web app open **3D room**, tick **Share live pose**, start the camera there, then type the room code in Unity and click **Start**.

## Enabling VR (untested: no headset was available)
The project includes `com.unity.xr.management` and `com.unity.xr.openxr`. To try a headset: Edit > Project Settings > XR Plug-in Management > Windows tab > tick **OpenXR**, add your headset's interaction profile under OpenXR, start the headset's OpenXR runtime (for example SteamVR or the Meta/Windows Mixed Reality app), then press Play. The HUD line shows `XR device active` when it works. The room currently uses a fixed camera, so a proper XR rig (head-tracked camera, hand controllers for the Start button) still has to be added and tested on real hardware; the IMGUI buttons are desktop-only.

## Tests and builds (batch mode, no window needed; close the Editor first)
```powershell
$u = "C:\Program Files\Unity\Hub\Editor\6000.6.7f1\Editor\Unity.exe"; $p = "<path to unity-client>"
& $u -batchmode -nographics -projectPath $p -runTests -testPlatform EditMode -testResults tests.xml -logFile tests.log
& $u -batchmode -nographics -projectPath $p -executeMethod Arvr.EditorTools.BuildScript.BuildWindows -quit -logFile build.log   # Builds/Windows/ARVR-Unity.exe (git-ignored)
```
Edit-mode tests (`Assets/Tests/EditMode`) cover the pose maths, trainer poses for four joint types on both sides, message and URL parsing, and the relay frame format.

## Verification status
**Verified on 19 November 2026:** the project compiles and all 32 edit-mode tests pass in batch mode (15 earlier + 9 HudMath + 8 on-device pose, incl. loading both models and running them on a blank frame). The room was also run in Play mode against the live backend and captured (`docs/screenshots/unity-room.png`: counter, phase label, progress bar, joint highlight, torso, floor grid). Reproduce with `Unity -projectPath unity-client -executeMethod Arvr.Editor.CaptureRoom.Run` (not batch mode). Project setting changed: Active Input Handling = Both (the Input System package from OpenXR otherwise opens a blocking dialog in the Editor).

See `docs/implementation-status.md` (Unity section) for what was verified and when; anything not listed there is untested.


## AR camera mode, live coach, sides and posture (30 November 2026)

- While you move, a coloured bar says **Keep going / A little further** (amber), **Correct! Hold it** (green), **Slow down** (red) or **I can't see you clearly** (grey). It judges range, speed and visibility only.
- **Side:** choose Left or Right before starting (web: Side list; Unity: Left/Right buttons).
- **Back lean:** on exercises where the trunk should stay upright, a lean of more than 20 degrees shows "Keep your back upright." It is a simple 2D estimate: leaning towards or away from the camera is not seen.
- **Push-up:** the app shows a caution because camera measurement was inaccurate in testing.
- **Voice:** web has voice cues; Unity has a "Voice cues" switch (Windows speech).
- **One-click start:** double-click `start-demo.bat` in the project folder, then press Play in Unity.
- **AR camera** (fifth mode): the webcam picture, mirrored, with your skeleton, a see-through trainer fitted to your shoulders and torso, the coloured exercising joint and the live coach. Screen-space AR guided by pose estimation (no ARCore / AR Foundation). Checked on a dataset still picture and that the webcam opens; not yet checked with a person exercising in front of the camera.

- **1 Dec 2026:** sets (1-3) with rest, countdown, session and hold timers, red **End session** button, finished summary, how-to text, demonstration trainer for all 13 exercises (`DemoFigure.cs`), menu **ARVR > Play demo** (`Editor/PlayDemo.cs`; set `ARVR_DEMO_DIR` to save a picture of each stage).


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
