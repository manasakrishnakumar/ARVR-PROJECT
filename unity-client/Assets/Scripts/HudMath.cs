using UnityEngine;

namespace Arvr
{
    /// <summary>Small pure helpers for the HUD and the figure highlight, kept apart from the MonoBehaviour so they can be unit tested.</summary>
    public static class HudMath
    {
        public static readonly Color Rest = new Color(0.64f, 0.70f, 0.75f);
        public static readonly Color Moving = new Color(0.98f, 0.75f, 0.14f);
        public static readonly Color Target = new Color(0.29f, 0.87f, 0.50f);

        public const float PanelLeft = 12f, PanelWidth = 470f;
        public static readonly Color Warn = new Color(0.97f, 0.44f, 0.44f);
        public static readonly Color Unknown = new Color(0.80f, 0.84f, 0.88f);

        /// <summary>Banner colour for a live cue level: green correct, amber keep going, red warning, grey cannot see.</summary>
        public static Color CoachColor(string level) => level == "good" ? Target : level == "go" ? Moving : level == "warn" ? Warn : Unknown;

        /// <summary>Trunk lean in degrees from upright (picture coordinates 0..1, aspect = width / height), or -1 when the torso is not clearly visible.</summary>
        public static float TorsoLean(Lm[] lm, float aspect)
        {
            if (!ArMath.TorsoVisible(lm)) return -1f;
            float dx = (lm[11].x + lm[12].x - lm[23].x - lm[24].x) / 2f * aspect;
            float dy = (lm[23].y + lm[24].y - lm[11].y - lm[12].y) / 2f; // positive when upright
            return dx * dx + dy * dy < 1e-12f ? -1f : Mathf.Atan2(Mathf.Abs(dx), dy) * Mathf.Rad2Deg;
        }

        /// <summary>The big verdict word for a live cue level.</summary>
        public static string Verdict(string level) => level == "good" ? "\u2714 CORRECT" : level == "go" ? "KEEP GOING" : level == "warn" ? "\u2716 FIX THIS" : "CAN'T SEE YOU";

        /// <summary>How far into the needed range the movement is, 0 to 1 (progress is the share of the full range).</summary>
        public static float Reach(float progress, float requiredFraction) => requiredFraction <= 0f ? 0f : Mathf.Clamp01(progress / requiredFraction);

        /// <summary>The movement as one line: where to stand, then the steps from the exercise definition.</summary>
        public static string HowTo(string name, string[] steps)
        {
            var n = (name ?? "").ToLowerInvariant();
            var camera = n.Contains("side-on") ? "Stand side-on to the camera." : n.Contains("front-on") ? "Face the camera." : "Keep the moving joint in view.";
            return steps == null || steps.Length == 0 ? camera : camera + " Steps: " + string.Join(" > ", steps) + ".";
        }

        /// <summary>The exercise's landmark names on the chosen side ("LEFT" or "RIGHT").</summary>
        public static string[] OnSide(string[] names, string side)
        {
            if (names == null) return new string[0];
            var result = new string[names.Length];
            for (int i = 0; i < names.Length; i++) result[i] = names[i].Replace("LEFT_", side + "_").Replace("RIGHT_", side + "_");
            return result;
        }

        /// <summary>How far (in normalised device units) to slide the 3D view right so its centre sits in the space beside the HUD panel:
        /// the share of the screen the panel covers, capped so very narrow windows still show something.</summary>
        public static float ViewShift(float screenWidth) => screenWidth <= 0f ? 0f : Mathf.Clamp((PanelLeft + PanelWidth) / screenWidth, 0f, 0.65f);

        /// <summary>Camera distance at which a scene of the given width fits in the space beside the panel (never closer than the minimum).</summary>
        public static float CameraDistance(float screenWidth, float screenHeight, float verticalFovDeg, float sceneWidth = 3.4f, float minimum = 3.6f)
        {
            if (screenWidth <= 0f || screenHeight <= 0f) return minimum;
            float freeShare = 1f - ViewShift(screenWidth);
            float widthPerUnitDistance = 2f * Mathf.Tan(verticalFovDeg * Mathf.Deg2Rad / 2f) * screenWidth / screenHeight;
            return Mathf.Max(minimum, sceneWidth / (freeShare * widthPerUnitDistance));
        }

        /// <summary>Share of the target repetitions done, 0 to 1 (0 when there is no target yet).</summary>
        public static float ProgressFraction(int reps, int target) => target <= 0 ? 0f : Mathf.Clamp01((float)reps / target);

        /// <summary>Colour of the exercising joint for a counter phase: grey at rest, amber while moving, green at the target.</summary>
        public static Color PhaseColor(string phase)
        {
            switch (phase)
            {
                case "target": return Target;
                case "moving_out":
                case "returning": return Moving;
                default: return Rest;
            }
        }

        /// <summary>Readable phase text for the HUD.</summary>
        public static string PhaseLabel(string phase)
        {
            switch (phase)
            {
                case "moving_out": return "Moving out";
                case "target": return "At target";
                case "returning": return "Returning";
                case "rest": return "Rest";
                default: return string.IsNullOrEmpty(phase) ? "Waiting" : phase;
            }
        }
    }
}
