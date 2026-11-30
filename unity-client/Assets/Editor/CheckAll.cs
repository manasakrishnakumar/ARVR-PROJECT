using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Arvr.Editor
{
    /// <summary>Plays the room and checks it end to end against the running backend: the trainer demo for EVERY exercise (repetitions,
    /// phases, saved result, a screenshot each), the AR view on a still picture (if ARVR_AR_PICTURE is set), and, only if ARVR_WEBCAM=1,
    /// that the webcam delivers frames to the AR view (numbers only: no camera picture is saved). Results go to ARVR_CHECK_DIR/unity.jsonl.
    /// Run (not batch mode): Unity -projectPath ... -executeMethod Arvr.Editor.CheckAll.Run</summary>
    [InitializeOnLoad]
    public static class CheckAll
    {
        const string Flag = "arvr.checkall";
        const double ExerciseSeconds = 34, ShotAt = 18;
        static readonly BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
        static int step = -1;
        static double stepStart, playStart = -1;
        static bool startedRun, shotTaken, stopping;
        static int maxReps, people, ticks;
        static readonly HashSet<string> phases = new HashSet<string>();
        static readonly HashSet<string> cues = new HashSet<string>();
        static readonly string[] RightSideChecks = { "elbow_flexion", "shoulder_abduction" };

        static CheckAll() { if (SessionState.GetBool(Flag, false)) EditorApplication.update += Tick; }

        public static void Run()
        {
            Directory.CreateDirectory(Dir);
            File.WriteAllText(Path.Combine(Dir, "unity.jsonl"), "");
            SessionState.SetBool(Flag, true);
            EditorSceneManager.OpenScene("Assets/Scenes/RehabRoom.unity");
            EditorApplication.EnterPlaymode();
        }

        static string Dir => Environment.GetEnvironmentVariable("ARVR_CHECK_DIR") ?? "check";
        static object Get(object o, string field) => o.GetType().GetField(field, Private | BindingFlags.Public).GetValue(o);
        static void Set(object o, string field, object v) => o.GetType().GetField(field, Private | BindingFlags.Public).SetValue(o, v);
        static void Call(RehabRoom room, string method) => room.StartCoroutine((IEnumerator)typeof(RehabRoom).GetMethod(method, Private).Invoke(room, null));
        static string Q(string s) => "\"" + (s ?? "").Replace("\\", "\\\\").Replace("\"", "'").Replace("\n", " ") + "\"";
        static void Write(string line) => File.AppendAllText(Path.Combine(Dir, "unity.jsonl"), line + "\n");

        static void Tick()
        {
            if (!EditorApplication.isPlaying) return;
            Application.runInBackground = true;
            double now = EditorApplication.timeSinceStartup;
            if (playStart < 0) playStart = now;
            if (now - playStart < 8) return; // let the exercise list load
            var room = UnityEngine.Object.FindFirstObjectByType<RehabRoom>();
            if (room == null) return;
            var exercises = (ExerciseApi.Exercise[])Get(room, "exercises");
            var picture = Environment.GetEnvironmentVariable("ARVR_AR_PICTURE");
            bool webcam = Environment.GetEnvironmentVariable("ARVR_WEBCAM") == "1";
            int demos = exercises.Length + RightSideChecks.Length;
            int arStill = demos, arCam = demos + (string.IsNullOrEmpty(picture) ? 0 : 1);
            int total = arCam + (webcam ? 1 : 0);
            if (step < 0) { step = 0; stepStart = now; Write("{\"exercises_loaded\":" + exercises.Length + "}"); }
            if (step >= total) { SessionState.SetBool(Flag, false); EditorApplication.Exit(0); return; }

            bool isDemo = step < demos;
            bool right = isDemo && step >= exercises.Length;
            int index = !isDemo ? 0 : right ? Mathf.Max(0, Array.FindIndex(exercises, x => x.id == RightSideChecks[step - exercises.Length])) : step;
            bool isStill = !isDemo && !string.IsNullOrEmpty(picture) && step == arStill;
            double t = now - stepStart;
            if (!startedRun)
            {
                var sourceType = typeof(RehabRoom).GetField("source", Private).FieldType;
                room.testPicture = null;
                Set(room, "rightSide", right);
                if (isDemo) { Set(room, "exerciseIndex", index); Set(room, "source", Enum.Parse(sourceType, "TrainerDemo")); }
                else
                {
                    Set(room, "exerciseIndex", Mathf.Max(0, Array.FindIndex(exercises, x => x.id == "elbow_flexion")));
                    Set(room, "source", Enum.Parse(sourceType, "ArCamera"));
                    if (isStill) { var tex = new Texture2D(2, 2, TextureFormat.RGB24, false); tex.LoadImage(File.ReadAllBytes(picture)); room.testPicture = tex; }
                }
                maxReps = 0; people = 0; ticks = 0; phases.Clear(); cues.Clear(); shotTaken = false; stopping = false; startedRun = true;
                Call(room, "StartSession");
                return;
            }
            maxReps = Mathf.Max(maxReps, (int)Get(room, "reps"));
            if (!stopping) { phases.Add((string)Get(room, "phase")); var cue = (string)Get(room, "coachText"); if (!string.IsNullOrEmpty(cue)) cues.Add(cue); }
            var pose = Get(room, "onDevice") as OnDevicePose;
            if (pose != null) { ticks++; if (pose.Latest != null) people++; }
            double length = isDemo ? ExerciseSeconds : 14;
            double shotAt = isDemo ? ShotAt : 10;
            if (!shotTaken && t > shotAt)
            {
                shotTaken = true;
                // the real webcam picture is never saved
                if (isDemo) ScreenCapture.CaptureScreenshot(Path.Combine(Dir, "unity_" + exercises[index].id + (right ? "_right" : "") + ".png"));
                else if (isStill) ScreenCapture.CaptureScreenshot(Path.Combine(Dir, "unity_ar_still.png"));
            }
            if (!stopping && t > length)
            {
                stopping = true;
                var view = pose?.View;
                var common = ",\"reps\":" + maxReps + ",\"target\":" + (int)Get(room, "target") + ",\"phases\":" + Q(string.Join(",", phases)) + ",\"cues\":" + Q(string.Join(" | ", cues)) +
                             ",\"status\":" + Q((string)Get(room, "status")) + ",\"feedback\":" + Q((string)Get(room, "feedback")) +
                             ",\"calibrated\":" + Q((string)Get(room, "calibratedText"));
                if (isDemo) Set(room, "status", (string)Get(room, "status"));
                SessionState.SetString(Flag + ".line", (isDemo ? "{\"exercise\":" + Q(exercises[index].id + (right ? " (right side)" : "")) : "{\"mode\":" + Q(isStill ? "ar_still" : "ar_webcam")) + common +
                    (isDemo ? "" : ",\"view\":" + Q(view == null ? "none" : view.width + "x" + view.height) + ",\"frames_checked\":" + ticks + ",\"frames_with_person\":" + people + ",\"pose_fps\":" + (pose == null ? 0 : (int)pose.Fps)));
                Call(room, "StopSession");
            }
            if (stopping && t > length + 4)
            {
                var result = Get(room, "result") as SessionApi.Completed;
                var action = result?.recommendation != null ? result.recommendation.action : "";
                Write(SessionState.GetString(Flag + ".line", "{") + ",\"suggestion\":" + Q(action) + "}");
                step++; stepStart = now; startedRun = false;
            }
        }
    }
}
