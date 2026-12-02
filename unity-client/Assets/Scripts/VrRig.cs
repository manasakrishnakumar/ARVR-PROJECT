using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;

namespace Arvr
{
    /// <summary>VR support for a PC-connected OpenXR headset. The on-screen panel (OnGUI) cannot be seen in a headset, so this adds a
    /// panel inside the room, makes the camera follow the head, and reads the controller buttons. Not yet tried on a headset.</summary>
    public class VrRig
    {
        /// <summary>True only on the press, not while the button stays down.</summary>
        public class Press
        {
            bool was;
            public bool Edge(bool down) { var hit = down && !was; was = down; return hit; }
        }

        /// <summary>Shows the in-room panel on the desktop too (for checking without a headset).</summary>
        public static bool Preview => System.Environment.GetEnvironmentVariable("ARVR_VR_PREVIEW") == "1";
        public const float FloorOriginZ = -2.2f; // where the person stands, looking towards the two figures

        readonly Transform panel; readonly Renderer back; readonly TextMesh title, body;
        readonly Press start = new Press(), next = new Press(), side = new Press();

        public VrRig()
        {
            panel = new GameObject("VR panel").transform;
            panel.position = new Vector3(0f, 2.35f, 0.9f);
            var quad = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.Destroy(quad.GetComponent<Collider>());
            quad.transform.SetParent(panel, false); quad.transform.localScale = new Vector3(2.6f, 0.95f, 0.02f);
            back = quad.GetComponent<Renderer>();
            title = Text(new Vector3(0f, 0.24f, -0.03f), 0.026f);
            body = Text(new Vector3(0f, -0.17f, -0.03f), 0.013f);
            panel.gameObject.SetActive(false);
        }

        TextMesh Text(Vector3 at, float size)
        {
            var t = new GameObject("Text").AddComponent<TextMesh>();
            t.transform.SetParent(panel, false); t.transform.localPosition = at;
            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            t.font = font; t.GetComponent<Renderer>().sharedMaterial = font.material;
            t.anchor = TextAnchor.MiddleCenter; t.alignment = TextAlignment.Center; t.fontSize = 90; t.characterSize = size;
            return t;
        }

        public void Show(bool visible, string heading, string lines, Color colour)
        {
            panel.gameObject.SetActive(visible);
            if (!visible) return;
            title.text = heading; body.text = lines; back.material.color = colour;
            title.color = body.color = new Color(0.03f, 0.08f, 0.11f);
        }

        /// <summary>Moves the camera with the headset (floor-level tracking).</summary>
        public static void FollowHead(Camera cam)
        {
            var head = InputDevices.GetDeviceAtXRNode(XRNode.CenterEye);
            if (cam == null || !head.isValid) return;
            if (head.TryGetFeatureValue(CommonUsages.centerEyePosition, out var p)) cam.transform.position = new Vector3(0f, 0f, FloorOriginZ) + p;
            if (head.TryGetFeatureValue(CommonUsages.centerEyeRotation, out var r)) cam.transform.rotation = r;
        }

        public static void UseFloorTracking()
        {
            var systems = new List<XRInputSubsystem>();
            SubsystemManager.GetSubsystems(systems);
            foreach (var s in systems) s.TrySetTrackingOriginMode(TrackingOriginModeFlags.Floor);
        }

        static bool Button(XRNode node, InputFeatureUsage<bool> usage)
        {
            var device = InputDevices.GetDeviceAtXRNode(node);
            return device.isValid && device.TryGetFeatureValue(usage, out var down) && down;
        }

        /// <summary>Right trigger or A: start / end. B: next exercise. Left trigger or X: switch side.</summary>
        public void Read(out bool startOrEnd, out bool nextExercise, out bool switchSide)
        {
            startOrEnd = start.Edge(Button(XRNode.RightHand, CommonUsages.triggerButton) || Button(XRNode.RightHand, CommonUsages.primaryButton));
            nextExercise = next.Edge(Button(XRNode.RightHand, CommonUsages.secondaryButton));
            switchSide = side.Edge(Button(XRNode.LeftHand, CommonUsages.triggerButton) || Button(XRNode.LeftHand, CommonUsages.primaryButton));
        }
    }
}
