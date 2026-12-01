using System.Collections;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Arvr.Editor
{
    /// <summary>One click demo: menu ARVR > Play demo opens the room, enters Play mode and starts the trainer demo (2 sets, short rest).
    /// Start the backend first (start-demo.bat). Also runnable with -executeMethod Arvr.Editor.PlayDemo.Run.</summary>
    [InitializeOnLoad]
    public static class PlayDemo
    {
        const string Flag = "arvr.playdemo";
        static double playStart = -1, doneAt = -1;
        static bool started;
        static readonly System.Collections.Generic.HashSet<string> saved = new System.Collections.Generic.HashSet<string>();
        static double lastShot = -10;

        static void Capture(RehabRoom room, string folder, double t)
        {
            var plan = typeof(RehabRoom).GetField("plan", BindingFlags.NonPublic | BindingFlags.Instance).GetValue(room) as SetPlan;
            var reps = (int)typeof(RehabRoom).GetField("reps", BindingFlags.NonPublic | BindingFlags.Instance).GetValue(room);
            string name = null;
            if (!started) { if (t > 5.5) name = "1_howto"; }
            else if (plan != null && plan.Current == SetPlan.Stage.Countdown && plan.Set == 1) name = "2_countdown";
            else if (plan != null && plan.Current == SetPlan.Stage.Work && plan.Set == 1 && reps >= 3) name = "3_set1";
            else if (plan != null && plan.Current == SetPlan.Stage.Rest) name = "4_rest";
            else if (plan != null && plan.Current == SetPlan.Stage.Work && plan.Set == 2 && reps >= 7) name = "5_set2";
            else if (plan != null && plan.Current == SetPlan.Stage.Done) { if (doneAt < 0) doneAt = t; if (t - doneAt > 3) name = "6_done"; }
            if (name != null && !saved.Contains(name) && t - lastShot > 0.5)
            {
                System.IO.Directory.CreateDirectory(folder);
                ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(folder, name + ".png"));
                saved.Add(name); lastShot = t;
                Debug.Log("DEMO " + name + " reps=" + reps);
            }
            if ((saved.Contains("6_done") && t - lastShot > 3) || t > 150) { SessionState.SetBool(Flag, false); EditorApplication.Exit(0); }
        }

        static PlayDemo() { if (SessionState.GetBool(Flag, false)) EditorApplication.update += Tick; }

        [MenuItem("ARVR/Play demo")]
        public static void Run()
        {
            if (EditorApplication.isPlaying) return;
            SessionState.SetBool(Flag, true);
            EditorSceneManager.OpenScene("Assets/Scenes/RehabRoom.unity");
            EditorApplication.update -= Tick;
            EditorApplication.update += Tick;
            playStart = -1;
            EditorApplication.EnterPlaymode();
        }

        static void Tick()
        {
            if (!EditorApplication.isPlaying) return;
            if (playStart < 0) playStart = EditorApplication.timeSinceStartup;
            double t = EditorApplication.timeSinceStartup - playStart;
            var room = Object.FindFirstObjectByType<RehabRoom>();
            if (room == null) return;
            var folder = System.Environment.GetEnvironmentVariable("ARVR_DEMO_DIR"); // optional: save a picture of each stage, then quit
            if (t > 5 && !string.IsNullOrEmpty(folder)) Capture(room, folder, t);
            if (t < 6 || started) return; // let the exercise list load
            started = true;
            if (string.IsNullOrEmpty(folder)) { EditorApplication.update -= Tick; SessionState.SetBool(Flag, false); }
            const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
            var wanted = System.Environment.GetEnvironmentVariable("ARVR_DEMO_EXERCISE"); // optional exercise id
            if (!string.IsNullOrEmpty(wanted))
            {
                var list = (ExerciseApi.Exercise[])typeof(RehabRoom).GetField("exercises", Private).GetValue(room);
                var index = System.Array.FindIndex(list, x => x.id == wanted);
                if (index >= 0) typeof(RehabRoom).GetField("exerciseIndex", Private).SetValue(room, index);
            }
            typeof(RehabRoom).GetField("sets", Private).SetValue(room, 2);
            typeof(RehabRoom).GetField("restSeconds", Private).SetValue(room, 15);
            room.StartCoroutine((IEnumerator)typeof(RehabRoom).GetMethod("StartSession", Private).Invoke(room, null));
        }
    }
}
