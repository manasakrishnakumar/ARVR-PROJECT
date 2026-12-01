using UnityEngine;

namespace Arvr
{
    /// <summary>Draws the AR camera view in OnGUI: the live picture (mirrored), the see-through trainer fitted to the user, the user's
    /// skeleton and the exercising joint. This is a screen-space overlay registered to the body by pose estimation; it does not use
    /// ARCore / AR Foundation plane tracking and needs no markers or headset.</summary>
    public static class ArOverlay
    {
        static readonly Color Skeleton = new Color(0.18f, 0.83f, 0.75f);
        static readonly Color GhostColor = new Color(0.98f, 0.75f, 0.14f, 0.55f);

        public static void Draw(Rect area, Texture picture, bool verticallyMirrored, Lm[] user, Lm[] trainer, int joint, Color jointColor, Color? skeletonColor = null)
        {
            var previous = GUI.color;
            GUI.color = Color.black; GUI.DrawTexture(area, Texture2D.whiteTexture);
            GUI.color = Color.white;
            var r = ArMath.FitRect(area, picture.width, picture.height);
            // texture coordinates: x flipped for the mirror view; y flipped when the camera delivers upside-down frames
            GUI.DrawTextureWithTexCoords(r, picture, new Rect(1f, verticallyMirrored ? 1f : 0f, -1f, verticallyMirrored ? -1f : 1f));

            var ghost = ArMath.Ghost(trainer, user, r, true);
            if (ghost != null)
                foreach (var b in PoseMath.Bones) Line(ghost[b[0]], ghost[b[1]], GhostColor, 12f);

            if (user != null)
            {
                foreach (var b in PoseMath.Bones)
                    if (user[b[0]].v >= ArMath.MinVisibility && user[b[1]].v >= ArMath.MinVisibility)
                        Line(ArMath.ToScreen(user[b[0]], r, true), ArMath.ToScreen(user[b[1]], r, true), skeletonColor ?? Skeleton, 7f);
                foreach (var i in PoseMath.JointIndices)
                    if (user[i].v >= ArMath.MinVisibility)
                        Dot(ArMath.ToScreen(user[i], r, true), i == joint ? 22f : 10f, i == joint ? jointColor : Color.white);
            }

            GUI.color = new Color(0f, 0f, 0f, 0.65f);
            var note = new Rect(r.x + 8, r.yMax - 30, Mathf.Min(r.width - 16, 520), 22);
            GUI.DrawTexture(note, Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(note, ArMath.TorsoVisible(user)
                ? "  Amber: trainer  |  teal: you  |  video stays local"
                : "  Step back until your shoulders and hips are in view.");
            GUI.color = previous;
        }

        static void Line(Vector2 a, Vector2 b, Color color, float width)
        {
            var d = b - a; float length = d.magnitude;
            if (length < 0.5f) return;
            var matrix = GUI.matrix; GUI.color = color;
            GUIUtility.RotateAroundPivot(Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, a);
            GUI.DrawTexture(new Rect(a.x, a.y - width / 2f, length, width), Texture2D.whiteTexture);
            GUI.matrix = matrix;
        }

        static void Dot(Vector2 p, float size, Color color) =>
            GUI.DrawTexture(new Rect(p.x - size / 2f, p.y - size / 2f, size, size), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, color, 0f, size / 2f);
    }
}
