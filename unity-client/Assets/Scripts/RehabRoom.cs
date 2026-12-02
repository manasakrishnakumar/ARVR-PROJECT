using System.Collections;
using UnityEngine;

namespace Arvr
{
    /// <summary>
    /// Desktop 3D rehabilitation room. Attach to an empty GameObject (the scene "Assets/Scenes/RehabRoom.unity" already does) and press Play.
    ///
    /// Angle sources:
    ///  - Trainer demo: a synthetic sweep between the exercise's illustrative start and target angles (sent as a DEMO session);
    ///  - Manual slider: you set the angle;
    ///  - AR camera: the webcam picture with your skeleton and a see-through trainer drawn over your body (pose estimated in Unity);
    ///  - On-device camera: the same pose estimation, shown as 3D figures in the room;
    ///  - Live from browser: the web app's 3D room page publishes your real webcam pose to a room code on the local backend
    ///    and this client shows it (pose estimation stays in the browser; the browser also does the counting).
    /// The backend, not Unity, counts repetitions and assesses quality. Research prototype; not a medical device.
    /// </summary>
    public class RehabRoom : MonoBehaviour
    {
        public string backendUrl = "http://127.0.0.1:8000";
        public string exerciseId = "elbow_flexion";
        public int level = 1;
        public float sendHz = 15f;
        public bool calibrate = true;

        enum Source { TrainerDemo, ManualSlider, LiveFromBrowser, OnDeviceCamera, ArCamera }
        /// <summary>Optional still picture used instead of the webcam (testing without a camera).</summary>
        [System.NonSerialized] public Texture2D testPicture;
        bool UsesCamera => source == Source.OnDeviceCamera || source == Source.ArCamera;
        OnDevicePose onDevice;
        Source source = Source.TrainerDemo;
        ExerciseApi.Exercise[] exercises = new ExerciseApi.Exercise[0];
        int exerciseIndex;
        bool running;
        float t0, lastSend, manualProgress = 0f;
        float angle = float.NaN;
        string roomCode = "";
        AnalysisClient client;
        RelayClient relay;
        SessionApi.Created session;
        SessionApi.Completed result;
        string phase = "waiting", feedback = "", status = "Press Start.", calibratedText = "";
        int reps, target;
        bool rightSide, voiceOn;
        int sets = 1, restSeconds = 30, serverTarget;
        SetPlan plan;
        float holdSince = -1f;
        string summary = "", lastRep = "";
        bool lastRepGood, sessionIsDemo = true;
        int goodReps, badReps;
        Score score = new Score();
        VrRig vr;
        float moveProgress, requiredFraction = 0.6f;
        GUIStyle verdictStyle;
        string coachLevel = "", coachText = "", posture = "";
        readonly Voice voice = new Voice();
        GUIStyle bannerStyle, panelStyle, endStyle;
        LandmarkFigure trainer, user;
        Vector2 scroll;
        GUIStyle bigStyle, titleStyle, pillStyle;
        Texture2D white;

        ExerciseApi.Exercise Current => exercises.Length > 0 ? exercises[Mathf.Clamp(exerciseIndex, 0, exercises.Length - 1)] : null;

        IEnumerator Start()
        {
            BuildRoom();
            vr = new VrRig();
            if (XrStatus.Active) VrRig.UseFloorTracking();
            trainer = new LandmarkFigure("Trainer", new Color(0.98f, 0.75f, 0.14f));
            user = new LandmarkFigure("You", new Color(0.18f, 0.83f, 0.75f));
            yield return ExerciseApi.Load(backendUrl, e => exercises = e);
            if (exercises.Length == 0)
            {
                // the backend is not up yet: keep the room usable with the default exercise
                exercises = new[] { new ExerciseApi.Exercise { id = "elbow_flexion", name = "Elbow flexion",
                    landmarks = new[] { "LEFT_SHOULDER", "LEFT_ELBOW", "LEFT_WRIST" }, start_angle_deg = 160, target_angle_deg = 50 } };
                status = "Backend not reachable: using the built-in elbow flexion. Start the backend and press Play again for all exercises.";
            }
            exerciseIndex = Mathf.Max(0, System.Array.FindIndex(exercises, x => x.id == exerciseId));
        }

        void BuildRoom()
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.transform.localScale = new Vector3(0.6f, 1, 0.5f);
            floor.GetComponent<Renderer>().material.color = new Color(0.17f, 0.23f, 0.26f);
            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wall.transform.position = new Vector3(0, 1.5f, 2.5f);
            wall.transform.localScale = new Vector3(8, 3, 0.1f);
            wall.GetComponent<Renderer>().material.color = new Color(0.11f, 0.16f, 0.19f);
            var light = new GameObject("Light").AddComponent<Light>();
            light.type = LightType.Directional;
            light.transform.rotation = Quaternion.Euler(50, -30, 0);
            Camera.main.transform.position = new Vector3(0, 1.3f, -3.6f);
            Camera.main.transform.LookAt(new Vector3(0, 1.0f, 0));
            Camera.main.clearFlags = CameraClearFlags.SolidColor;
            Camera.main.backgroundColor = new Color(0.05f, 0.08f, 0.11f);
            // floor grid and a teal rim light so the figures stand out
            var gridColor = new Color(0.20f, 0.34f, 0.38f);
            for (int i = -6; i <= 6; i++)
            {
                GridLine(new Vector3(i * 0.5f, 0.005f, 0), new Vector3(0.012f, 0.004f, 5.0f), gridColor);
                GridLine(new Vector3(0, 0.005f, i * 0.4f), new Vector3(6.0f, 0.004f, 0.012f), gridColor);
            }
            var rim = new GameObject("Rim light").AddComponent<Light>();
            rim.type = LightType.Point; rim.color = new Color(0.18f, 0.83f, 0.75f); rim.intensity = 1.2f; rim.range = 7f;
            rim.transform.position = new Vector3(0, 2.4f, 1.8f);
        }

        static void GridLine(Vector3 pos, Vector3 scale, Color color)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Destroy(g.GetComponent<Collider>());
            g.transform.position = pos; g.transform.localScale = scale;
            g.GetComponent<Renderer>().material.color = color;
        }

        string Side => rightSide ? "RIGHT" : "LEFT";

        IEnumerator StartSession()
        {
            var ex = Current;
            if (ex == null) yield break;
            result = null; reps = 0; target = 0; calibratedText = ""; feedback = ""; phase = "waiting"; angle = float.NaN; coachLevel = coachText = posture = "";
            plan = null; holdSince = -1f; summary = ""; lastRep = ""; goodReps = badReps = 0; moveProgress = 0f; score = new Score();
            requiredFraction = level == 1 ? 0.6f : level == 2 ? 0.75f : 0.9f; // the levels' range fractions in the exercise definitions
            if (source == Source.LiveFromBrowser)
            {
                if (string.IsNullOrWhiteSpace(roomCode)) { status = "Type the room code shown on the web app's 3D room page."; yield break; }
                relay = new RelayClient();
                var rtask = relay.ConnectAsync(backendUrl, roomCode.Trim().ToUpperInvariant());
                while (!rtask.IsCompleted) yield return null;
                status = relay.Connected ? "Connected. Start the camera on the web page and move." : $"Could not join the room ({relay.LastError}).";
                running = relay.Connected;
                yield break;
            }
            status = "Creating session...";
            bool synthetic = !UsesCamera || testPicture != null;
            sessionIsDemo = synthetic; // the demo and the slider are synthetic: always a demo session; a real camera is not
            yield return SessionApi.Create(backendUrl, ex.id, level, synthetic, s => session = s, sets, Side.ToLowerInvariant());
            client = new AnalysisClient();
            var task = client.ConnectAsync(backendUrl, ex.id, level, session?.id, session?.ws_key, calibrate);
            while (!task.IsCompleted) yield return null;
            status = client.Connected ? (calibrate ? "Streaming. Calibrating to the range you move in (about 5 seconds)." : "Streaming to the backend.")
                                      : $"Backend not reachable ({client.LastError}); the room still runs.";
            if (UsesCamera)
            {
                onDevice = testPicture != null ? new OnDevicePose(testPicture) : new OnDevicePose();
                if (onDevice.Error != null) { status = onDevice.Error; onDevice = null; client?.Dispose(); client = null; yield break; }
                status = "On-device pose (BlazePose via Unity Inference Engine). Stand in view of the camera.";
            }
            t0 = Time.time; running = true;
            plan = new SetPlan(sets, restSeconds, Time.time);
        }

        IEnumerator StopSession()
        {
            if (plan != null) summary = $"Session finished: {reps} reps in {SetPlan.Clock(plan.Elapsed(Time.time))}   {score.Summary}";
            running = false; holdSince = -1f;
            client?.Dispose(); client = null;
            relay?.Dispose(); relay = null;
            onDevice?.Dispose(); onDevice = null;
            var exercise = Current;
            if (session != null && reps > 0) yield return SessionApi.Complete(backendUrl, session.id, c => result = c);
            // only real camera sessions that the backend judged correct count towards the next level
            if (!sessionIsDemo && exercise != null && result?.recommendation != null && result.recommendation.passed) LevelLock.RecordPass(exercise.id, level);
            session = null;
            status = "Stopped.";
        }

        /// <summary>Keeps both figures visible beside the HUD panel at any window size (desktop only; a headset controls its own view).</summary>
        void FrameCamera()
        {
            var cam = Camera.main;
            if (cam == null || XrStatus.Active) return;
            cam.ResetProjectionMatrix();
            var look = new Vector3(0, 1.0f, 0);
            var back = (new Vector3(0, 1.3f, -3.6f) - look).normalized;
            float distance = HudMath.CameraDistance(Screen.width, Screen.height, cam.fieldOfView);
            cam.transform.position = look + back * distance;
            cam.transform.LookAt(look);
            var m = cam.projectionMatrix;
            m[0, 2] -= HudMath.ViewShift(Screen.width); // off-centre projection: the middle of the scene moves right
            cam.projectionMatrix = m;
        }

        /// <summary>In a headset: the camera follows the head, the panel in the room shows the session and the controllers drive it.</summary>
        void UpdateVr()
        {
            if (vr == null) return;
            bool show = XrStatus.Active || VrRig.Preview;
            var ex = Current;
            if (XrStatus.Active)
            {
                VrRig.FollowHead(Camera.main);
                vr.Read(out var toggle, out var nextExercise, out var switchSide);
                if (toggle) StartCoroutine(running ? StopSession() : StartSession());
                if (!running && nextExercise && exercises.Length > 0) exerciseIndex = (exerciseIndex + 1) % exercises.Length;
                if (!running && switchSide) rightSide = !rightSide;
            }
            if (!show || ex == null) { vr.Show(false, "", "", Color.white); return; }
            var cue = posture != "" ? "warn" : coachLevel;
            if (!running)
                vr.Show(true, ex.name, $"{Side.ToLowerInvariant()} side, level {level}. Copy the yellow trainer.\n{summary}\nRight trigger: start   B: next exercise   Left trigger: side", HudMath.Unknown);
            else if (plan != null && !Working)
                vr.Show(true, plan.Headline(Time.time), $"Set {plan.Set} of {plan.Sets}   {score.Summary}\nRight trigger: end session", HudMath.Moving);
            else
                vr.Show(true, HudMath.Verdict(cue), $"{(posture != "" ? posture : coachText)}\nReps {(plan != null ? plan.RepsThisSet(reps, target) : reps)} / {target}   {score.Summary}\n{lastRep}\nRight trigger: end session", HudMath.CoachColor(cue));
        }

        void Update()
        {
            FrameCamera();
            UpdateVr();
            var ex = Current;
            if (ex == null) return;
            // the trainer always shows the exercise's illustrative movement
            var sided = HudMath.OnSide(ex.landmarks, Side);
            // the trainer always demonstrates how the exercise is done
            trainer.Apply(DemoFigure.Pose(ex.id, PoseMath.Progress01(Time.time, 5f), rightSide) ?? PoseMath.Trainer(sided, ex.start_angle_deg, ex.target_angle_deg, Side, PoseMath.Progress01(Time.time)), -1.1f);
            // the exercising joint is the middle landmark of the exercise's three; it is coloured by the counter phase
            int joint = sided.Length >= 2 && PoseMath.Index.TryGetValue(sided[1], out var li) ? li : -1;
            trainer.Highlight(joint, HudMath.Moving);
            user.Highlight(joint, running && coachLevel != "" ? HudMath.CoachColor(posture != "" ? "warn" : coachLevel) : HudMath.PhaseColor(phase));
            if (!running) { user.SetVisible(false); return; }

            if (source == Source.LiveFromBrowser)
            {
                if (relay != null && relay.TryGetLatest(out var f))
                {
                    user.Apply(PoseMath.FromFlat(f.lm), 1.1f);
                    angle = f.has_angle ? f.angle : float.NaN;
                    phase = f.phase; reps = f.counted_reps; target = f.target_reps;
                    if (!string.IsNullOrEmpty(f.feedback)) feedback = $"{f.label}: {f.feedback}";
                }
                if (relay != null && !relay.Connected) status = $"Relay disconnected ({relay.LastError}).";
                return;
            }

            var t = Time.time - t0;
            if (plan != null)
            {
                var before = plan.Current;
                plan.Tick(reps, target, Time.time);
                if (plan.Current == SetPlan.Stage.Done && before != SetPlan.Stage.Done) { StartCoroutine(StopSession()); return; }
                if (voiceOn && plan.Current != before) voice.Say(plan.Current == SetPlan.Stage.Rest ? "Rest now." : plan.Current == SetPlan.Stage.Work ? "Go." : "Get ready.");
            }
            if (UsesCamera && onDevice != null)
            {
                onDevice.Tick();
                if (onDevice.Latest != null)
                {
                    user.Apply(onDevice.Latest, 1.1f);
                    var names = sided;
                    var view = onDevice.View;
                    float lean = HudMath.TorsoLean(onDevice.Latest, view != null ? (float)view.width / view.height : 1f);
                    posture = ex.upright_torso_max_deg > 0f && lean > ex.upright_torso_max_deg ? "Keep your back upright." : "";
                    if (voiceOn && posture != "") voice.Say(posture);
                    if (names != null && names.Length >= 3 && PoseMath.Index.TryGetValue(names[0], out var ia) && PoseMath.Index.TryGetValue(names[1], out var ib) && PoseMath.Index.TryGetValue(names[2], out var ic))
                    {
                        var a = BlazeMath.AngleIfConfident(onDevice.Latest, ia, ib, ic);
                        angle = a ?? float.NaN;
                        if (client != null && Working && Time.time - lastSend >= 1f / sendHz) { lastSend = Time.time; client.Send(t, a); }
                    }
                }
                if (onDevice.Latest == null)
                {
                    angle = float.NaN; posture = "";
                    if (client != null && Working && Time.time - lastSend >= 1f / sendHz) { lastSend = Time.time; client.Send(t, null); } // nobody in view: the coach says so
                }
                if (source == Source.ArCamera) { trainer.SetVisible(false); user.SetVisible(false); } // the AR view draws its own overlay
                DrainClient();
                return;
            }
            // the demo figure starts each set from the start position, so its first repetition is a whole one
            float progress = source == Source.TrainerDemo ? PoseMath.Progress01(plan == null ? t : Working ? plan.InStage(Time.time) : 0f) : manualProgress;
            angle = ex.start_angle_deg + progress * (ex.target_angle_deg - ex.start_angle_deg);
            user.Apply(DemoFigure.Pose(ex.id, progress, rightSide) ?? PoseMath.Trainer(sided, ex.start_angle_deg, ex.target_angle_deg, Side, progress), 1.1f);
            if (client != null && Working && Time.time - lastSend >= 1f / sendHz) { lastSend = Time.time; client.Send(t, angle); }
            DrainClient();
        }

        bool Working => plan == null || plan.Current == SetPlan.Stage.Work;

        void DrainClient()
        {
            while (client != null && client.TryDequeue(out var m))
            {
                if (m.type == "hello") target = m.target_reps;
                else if (m.type == "calibrated") { calibratedText = $"Calibrated range: {m.start:F0}° to {m.target:F0}° (what you demonstrated, not a target)."; status = "Streaming to the backend."; }
                else if (m.type == "state")
                {
                    phase = m.phase; reps = m.counted_reps; coachLevel = m.coach_level; coachText = m.coach_text; moveProgress = m.calibrating ? 0f : m.progress;
                    holdSince = phase == "target" ? (holdSince < 0f ? Time.time : holdSince) : -1f;
                    if (voiceOn && coachLevel == "warn") voice.Say(coachText);
                }
                else if (m.type == "rep")
                {
                    lastRepGood = m.label == "acceptable"; if (lastRepGood) goodReps++; else badReps++;
                    score.Add(lastRepGood, m.counted);
                    lastRep = (lastRepGood ? "\u2714 Repetition correct. " : "\u2716 Not correct. ") + m.feedback;
                    feedback = ""; if (voiceOn) voice.Say(m.feedback);
                }
                else if (m.type == "error") status = m.detail;
            }
        }

        void OnGUI()
        {
            EnsureStyles();
            if (running && source == Source.ArCamera && onDevice?.View != null && Current != null)
            {
                var c = Current;
                float left = HudMath.PanelLeft + HudMath.PanelWidth + 8f;
                var cs = HudMath.OnSide(c.landmarks, Side);
                int j = cs.Length >= 2 && PoseMath.Index.TryGetValue(cs[1], out var ji) ? ji : -1;
                var guide = PoseMath.Trainer(cs, c.start_angle_deg, c.target_angle_deg, Side, PoseMath.Progress01(Time.time));
                ArOverlay.Draw(new Rect(left, 0, Mathf.Max(1f, Screen.width - left), Screen.height), onDevice.View, onDevice.ViewVerticallyMirrored,
                               onDevice.Latest, guide, j, HudMath.PhaseColor(phase), HudMath.CoachColor(posture != "" ? "warn" : coachLevel));
                Banner(new Rect(left + 12, 12, Mathf.Max(1f, Screen.width - left - 24), 76));
            }
            GUILayout.BeginArea(new Rect(HudMath.PanelLeft, 12, HudMath.PanelWidth, Screen.height - 24), panelStyle);
            GUILayout.Label("ARVR Rehabilitation Room", titleStyle);
            GUILayout.Label("Research prototype, not a medical device");
            var ex = Current;
            if (!running)
            {
                GUILayout.Label("Exercise:");
                scroll = GUILayout.BeginScrollView(scroll, GUILayout.Height(66));
                var names = new string[exercises.Length];
                for (int i = 0; i < names.Length; i++) names[i] = exercises[i].name;
                exerciseIndex = GUILayout.SelectionGrid(exerciseIndex, names, 2);
                GUILayout.EndScrollView();
                GUILayout.BeginHorizontal();
                GUILayout.Label("Level:");
                int open = ex != null ? LevelLock.Unlocked(ex.id) : 1;
                if (level > open) level = open;
                for (int l = 1; l <= 3; l++)
                {
                    GUI.enabled = l <= open;
                    if (GUILayout.Toggle(level == l, l <= open ? l.ToString() : l + " locked", GUI.skin.button, GUILayout.Width(l <= open ? 40 : 70))) level = l;
                    GUI.enabled = true;
                }
                calibrate = GUILayout.Toggle(calibrate, "Calibrate to my range");
                GUILayout.EndHorizontal();
                if (ex != null && LevelLock.Unlocked(ex.id) < 3)
                {
                    int next = LevelLock.Unlocked(ex.id);
                    GUILayout.Label($"Level {next + 1} opens after {LevelLock.PassesNeeded} correct camera sessions at level {next} (done: {Mathf.Min(LevelLock.Passes(ex.id, next), LevelLock.PassesNeeded)}).");
                }
                GUILayout.BeginHorizontal();
                GUILayout.Label("Side:", GUILayout.Width(40));
                if (GUILayout.Toggle(!rightSide, "Left", GUI.skin.button, GUILayout.Width(60))) rightSide = false;
                if (GUILayout.Toggle(rightSide, "Right", GUI.skin.button, GUILayout.Width(60))) rightSide = true;
                voiceOn = GUILayout.Toggle(voiceOn, "Voice cues");
                GUILayout.EndHorizontal();
                source = (Source)GUILayout.SelectionGrid((int)source, new[] { "Trainer demo", "Manual slider", "Live from browser", "On-device camera", "AR camera" }, 3);
                if (source == Source.LiveFromBrowser)
                {
                    GUILayout.BeginHorizontal(); GUILayout.Label("Room code:"); roomCode = GUILayout.TextField(roomCode, 12); GUILayout.EndHorizontal();
                }
                GUILayout.BeginHorizontal();
                GUILayout.Label("Sets:", GUILayout.Width(40));
                for (int n = 1; n <= 3; n++) if (GUILayout.Toggle(sets == n, n.ToString(), GUI.skin.button, GUILayout.Width(36))) sets = n;
                GUILayout.Label("Rest:", GUILayout.Width(40));
                foreach (var r in new[] { 15, 30, 60 }) if (GUILayout.Toggle(restSeconds == r, r + " s", GUI.skin.button, GUILayout.Width(50))) restSeconds = r;
                GUILayout.EndHorizontal();
                if (summary != "") GUILayout.Label(summary, pillStyle);
                if (GUILayout.Button("Start", GUILayout.Height(30))) StartCoroutine(StartSession());
                GUILayout.Label("The yellow trainer is showing you how to do it.");
                if (ex?.phases != null) GUILayout.Label(HudMath.HowTo(ex.name, System.Array.ConvertAll(ex.phases, p => p.description)));
            }
            else
            {
                if (source == Source.ManualSlider) manualProgress = GUILayout.HorizontalSlider(manualProgress, 0f, 1f);
                if (GUILayout.Button("END SESSION (saves)", endStyle, GUILayout.Height(34))) StartCoroutine(StopSession());
            }
            GUILayout.Label($"{ex?.name}  ·  {Side.ToLowerInvariant()} side  ·  level {level}  ·  {XrStatus.Describe()}");
            if (!string.IsNullOrEmpty(ex?.caution)) { var was = GUI.color; GUI.color = HudMath.Warn; GUILayout.Label(ex.caution); GUI.color = was; }
            if (plan != null)
            {
                var hold = holdSince >= 0f ? $"  ·  holding {Time.time - holdSince:F1} s" : "";
                GUILayout.Label($"{plan.Headline(Time.time)}   Set {plan.Set} of {plan.Sets}  ·  time {SetPlan.Clock(plan.Elapsed(Time.time))}{hold}", pillStyle);
            }
            if (running && Working)
            {
                Banner(GUILayoutUtility.GetRect(1, 70, GUILayout.ExpandWidth(true)));
                var meter = GUILayoutUtility.GetRect(1, 18, GUILayout.ExpandWidth(true));
                float reach = HudMath.Reach(moveProgress, requiredFraction);
                var old = GUI.color;
                GUI.color = new Color(1, 1, 1, 0.18f); GUI.DrawTexture(meter, white);
                GUI.color = HudMath.CoachColor(posture != "" ? "warn" : coachLevel); GUI.DrawTexture(new Rect(meter.x, meter.y, meter.width * reach, meter.height), white);
                GUI.color = old; GUI.Label(meter, reach >= 1f ? "Target reached" : $"{reach * 100f:F0}% of the way to the target", pillStyle);
            }
            if (lastRep != "") { var old = GUI.color; GUI.color = lastRepGood ? HudMath.Target : HudMath.Warn; GUILayout.Label(lastRep, pillStyle); GUI.color = old; }
            if (running) GUILayout.Label($"Correct: {goodReps}   Needs work: {badReps}   {score.Summary}", pillStyle);
            GUILayout.BeginHorizontal();
            GUILayout.Label($"{(plan != null ? plan.RepsThisSet(reps, target) : reps)} / {(target > 0 ? target.ToString() : "-")}", bigStyle, GUILayout.Width(150));
            var prev = GUI.color; GUI.color = HudMath.PhaseColor(phase);
            GUILayout.Label(HudMath.PhaseLabel(phase), pillStyle, GUILayout.Width(130));
            GUI.color = prev;
            GUILayout.Label($"Angle: {(float.IsNaN(angle) ? "n/a" : angle.ToString("F0") + "°")}");
            GUILayout.EndHorizontal();
            var bar = GUILayoutUtility.GetRect(1, 12, GUILayout.ExpandWidth(true));
            GUI.color = new Color(1, 1, 1, 0.18f); GUI.DrawTexture(bar, white);
            GUI.color = HudMath.Target; GUI.DrawTexture(new Rect(bar.x, bar.y, bar.width * HudMath.ProgressFraction(plan != null ? plan.RepsThisSet(reps, target) : reps, target), bar.height), white);
            GUI.color = prev;
            if (!string.IsNullOrEmpty(calibratedText)) GUILayout.Label(calibratedText);
            GUILayout.Label(feedback);
            GUILayout.Label(status);
            if (result?.recommendation != null)
            {
                var r = result.recommendation;
                GUILayout.Label($"Suggestion: {r.action} → level {r.next_level}" + (result.saved_to_history ? " (saved)" : " (demo/guest: not saved)"));
                foreach (var reason in r.reasons) GUILayout.Label("• " + reason);
                GUILayout.Label(r.safety_note);
            }
            GUILayout.EndArea();
        }

        /// <summary>The live cue: a coloured bar with one short instruction. A posture warning takes priority.</summary>
        void Banner(Rect r)
        {
            var text = posture != "" ? posture : coachText;
            if (string.IsNullOrEmpty(text)) return;
            var was = GUI.color;
            GUI.color = HudMath.CoachColor(posture != "" ? "warn" : coachLevel); GUI.DrawTexture(r, white);
            GUI.color = Color.white;
            var level_ = posture != "" ? "warn" : coachLevel;
            if (r.height >= 60f)
            {
                GUI.Label(new Rect(r.x, r.y + 2, r.width, r.height * 0.55f), HudMath.Verdict(level_), verdictStyle);
                GUI.Label(new Rect(r.x, r.y + r.height * 0.52f, r.width, r.height * 0.46f), text, bannerStyle);
            }
            else GUI.Label(r, text, bannerStyle);
            GUI.color = was;
        }

        void EnsureStyles()
        {
            if (bigStyle != null) return;
            white = Texture2D.whiteTexture;
            bigStyle = new GUIStyle(GUI.skin.label) { fontSize = 40, fontStyle = FontStyle.Bold };
            titleStyle = new GUIStyle(GUI.skin.label) { fontSize = 20, fontStyle = FontStyle.Bold };
            pillStyle = new GUIStyle(GUI.skin.label) { fontSize = 16, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            bannerStyle = new GUIStyle(GUI.skin.label) { fontSize = 17, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = true };
            bannerStyle.normal.textColor = new Color(0.04f, 0.09f, 0.13f); bannerStyle.hover.textColor = bannerStyle.normal.textColor;
            var panel = new Texture2D(1, 1); panel.SetPixel(0, 0, new Color(0.05f, 0.09f, 0.13f, 0.92f)); panel.Apply();
            panelStyle = new GUIStyle(GUI.skin.box) { padding = new RectOffset(12, 12, 8, 8) };
            panelStyle.normal.background = panel;
            verdictStyle = new GUIStyle(bannerStyle) { fontSize = 28 };
            var red = new Texture2D(1, 1); red.SetPixel(0, 0, new Color(0.86f, 0.15f, 0.15f)); red.Apply();
            endStyle = new GUIStyle(GUI.skin.button) { fontSize = 15, fontStyle = FontStyle.Bold };
            endStyle.normal.background = endStyle.hover.background = endStyle.active.background = red;
            endStyle.normal.textColor = endStyle.hover.textColor = endStyle.active.textColor = Color.white;
        }

        void OnDestroy() { client?.Dispose(); relay?.Dispose(); onDevice?.Dispose(); voice.Dispose(); }
    }
}
