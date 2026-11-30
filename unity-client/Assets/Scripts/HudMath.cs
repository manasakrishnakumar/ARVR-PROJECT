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
