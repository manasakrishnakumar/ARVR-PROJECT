using System.Collections.Generic;
using UnityEngine;

namespace Arvr
{
    /// <summary>Demonstration poses that show HOW to do each exercise, for the virtual trainer. The same table as the web app
    /// (demoFigure.ts): limb directions in degrees from straight down (positive = forward in a side view, outward in a front view),
    /// trunk from straight up (positive = leaning forward). Illustrative, not recorded motion.</summary>
    public static class DemoFigure
    {
        public class Demo { public bool front, floorArms; public float[] start, end; }
        static Demo D(bool front, float[] start, float[] end, bool floorArms = false) => new Demo { front = front, start = start, end = end, floorArms = floorArms };

        // [trunk, thighA, shinA, thighB, shinB, upperArmA, forearmA, upperArmB, forearmB]
        public static readonly Dictionary<string, Demo> All = new Dictionary<string, Demo>
        {
            { "elbow_flexion", D(false, new float[] {0,0,0,0,0,0,20,0,5}, new float[] {0,0,0,0,0,0,130,0,5}) },
            { "shoulder_flexion", D(false, new float[] {0,0,0,0,0,20,20,0,5}, new float[] {0,0,0,0,0,100,100,0,5}) },
            { "shoulder_extension", D(false, new float[] {0,0,0,0,0,-10,-10,0,5}, new float[] {0,0,0,0,0,-45,-45,0,5}) },
            { "shoulder_abduction", D(true, new float[] {0,4,4,4,4,20,20,8,8}, new float[] {0,4,4,4,4,90,90,8,8}) },
            { "arm_raise_overhead", D(true, new float[] {0,4,4,4,4,30,30,8,8}, new float[] {0,4,4,4,4,150,150,8,8}) },
            { "hip_flexion", D(false, new float[] {0,3,0,0,0,5,10,0,5}, new float[] {0,80,0,0,0,5,10,0,5}) },
            { "hip_abduction", D(true, new float[] {0,4,4,4,4,10,10,10,10}, new float[] {0,30,30,4,4,10,10,10,10}) },
            { "knee_flexion", D(false, new float[] {0,0,-10,0,0,5,10,0,5}, new float[] {0,0,-90,0,0,5,10,0,5}) },
            { "knee_extension_seated", D(false, new float[] {0,90,5,90,5,15,60,15,60}, new float[] {0,90,75,90,5,15,60,15,60}) },
            { "sit_to_stand", D(false, new float[] {5,5,-5,5,-5,10,15,10,15}, new float[] {20,85,0,85,0,45,60,45,60}) },
            { "squat", D(false, new float[] {5,5,0,5,0,10,15,10,15}, new float[] {40,65,-30,65,-30,80,85,80,85}) },
            { "lunge", D(false, new float[] {0,25,0,-25,-25,5,15,5,15}, new float[] {5,75,-15,-10,-80,5,15,5,15}) },
            { "push_up", D(false, new float[] {78,-70,-70,-70,-70,0,5,0,5}, new float[] {86,-84,-84,-84,-84,-55,45,-55,45}, true) },
        };

        static Vector2 Move(Vector2 p, float deg, float len, float sign) =>
            new Vector2(p.x + sign * Mathf.Sin(deg * Mathf.Deg2Rad) * len, p.y + Mathf.Cos(deg * Mathf.Deg2Rad) * len);

        /// <summary>33 landmarks (the layout the figures use) at progress 0..1, or null for an exercise without a demo.</summary>
        public static Lm[] Pose(string exerciseId, float progress, bool rightSide = false)
        {
            if (exerciseId == null || !All.TryGetValue(exerciseId, out var d)) return null;
            float t = Mathf.Clamp01(progress);
            var a = new float[9];
            for (int i = 0; i < 9; i++) a[i] = Mathf.Lerp(d.start[i], d.end[i], t);
            var hip = new Vector2(0.5f, 0.5f);
            float rad = a[0] * Mathf.Deg2Rad;
            var neck = new Vector2(hip.x + Mathf.Sin(rad) * 0.28f, hip.y - Mathf.Cos(rad) * 0.28f);
            var head = new Vector2(neck.x + Mathf.Sin(rad) * 0.09f, neck.y - Mathf.Cos(rad) * 0.09f);
            float half = d.front ? 0.07f : 0.02f;
            var pts = new Vector2[2][]; // [side][shoulder, elbow, wrist, hip, knee, ankle]; side 0 exercises
            for (int s = 0; s < 2; s++)
            {
                float sign = s == 0 ? 1f : -1f, limb = d.front ? sign : 1f;
                var sh = new Vector2(neck.x + sign * half, neck.y + 0.02f);
                var el = Move(sh, a[s == 0 ? 5 : 7], 0.15f, limb);
                var h = new Vector2(hip.x + sign * half * 0.8f, hip.y);
                var kn = Move(h, a[s == 0 ? 1 : 3], 0.2f, limb);
                pts[s] = new[] { sh, el, Move(el, a[s == 0 ? 6 : 8], 0.14f, limb), h, kn, Move(kn, a[s == 0 ? 2 : 4], 0.2f, limb) };
            }
            float lowest = d.floorArms ? pts[0][2].y : Mathf.Max(pts[0][5].y, pts[1][5].y);
            float dy = 0.95f - lowest;
            var lm = new Lm[33];
            for (int i = 0; i < 33; i++) lm[i] = new Lm(head.x, head.y + dy, 0f, 1f);
            // landmark numbers: left = 11,13,15,23,25,27 and right = the next number
            int[] left = { 11, 13, 15, 23, 25, 27 };
            for (int s = 0; s < 2; s++)
            {
                int offset = (s == 0) == rightSide ? 1 : 0; // the exercising side goes to the chosen side
                for (int j = 0; j < 6; j++)
                {
                    var p = pts[s][j];
                    // in a front view the right side must appear mirrored
                    float x = rightSide && d.front ? 1f - p.x : p.x;
                    lm[left[j] + offset] = new Lm(x, p.y + dy, !d.front && s == 1 ? 0.08f : 0f, 1f);
                }
            }
            return lm;
        }
    }
}
