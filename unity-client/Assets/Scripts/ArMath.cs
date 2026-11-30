using UnityEngine;

namespace Arvr
{
    /// <summary>Pure geometry for the AR camera mode (screen-space overlay): where the camera picture goes, where a landmark lands on
    /// screen, and how the see-through trainer is fitted onto the user's body. Kept apart from drawing so it can be unit tested.</summary>
    public static class ArMath
    {
        public const float MinVisibility = 0.5f;

        /// <summary>The largest rectangle with the picture's shape that fits inside the area, centred.</summary>
        public static Rect FitRect(Rect area, float textureWidth, float textureHeight)
        {
            if (textureWidth <= 0f || textureHeight <= 0f || area.width <= 0f || area.height <= 0f) return area;
            float scale = Mathf.Min(area.width / textureWidth, area.height / textureHeight);
            float w = textureWidth * scale, h = textureHeight * scale;
            return new Rect(area.x + (area.width - w) / 2f, area.y + (area.height - h) / 2f, w, h);
        }

        /// <summary>Screen position (y down, as in OnGUI) of a landmark given in picture coordinates 0..1. Mirrored = like a mirror.</summary>
        public static Vector2 ToScreen(Lm l, Rect picture, bool mirrored) =>
            new Vector2(picture.x + (mirrored ? 1f - l.x : l.x) * picture.width, picture.y + l.y * picture.height);

        public static bool TorsoVisible(Lm[] lm) =>
            lm != null && lm.Length >= 33 && lm[11].v >= MinVisibility && lm[12].v >= MinVisibility && lm[23].v >= MinVisibility && lm[24].v >= MinVisibility;

        /// <summary>The trainer's landmarks moved and scaled so its shoulder centre and torso length match the user's, in screen pixels.
        /// Returns null when the user's shoulders and hips are not confidently visible.</summary>
        public static Vector2[] Ghost(Lm[] trainer, Lm[] user, Rect picture, bool mirrored)
        {
            if (trainer == null || !TorsoVisible(user)) return null;
            Vector2 U(int i) => ToScreen(user[i], picture, mirrored);
            Vector2 T(int i) => new Vector2(trainer[i].x, trainer[i].y);
            var userShoulders = (U(11) + U(12)) / 2f; var userHips = (U(23) + U(24)) / 2f;
            var trainerShoulders = (T(11) + T(12)) / 2f; var trainerHips = (T(23) + T(24)) / 2f;
            float trainerTorso = (trainerHips - trainerShoulders).magnitude;
            if (trainerTorso < 1e-5f) return null;
            float scale = (userHips - userShoulders).magnitude / trainerTorso;
            var points = new Vector2[trainer.Length];
            for (int i = 0; i < trainer.Length; i++)
            {
                var d = T(i) - trainerShoulders;
                if (mirrored) d.x = -d.x;
                points[i] = userShoulders + d * scale;
            }
            return points;
        }
    }
}
