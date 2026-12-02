using UnityEditor;
using UnityEditor.XR.Management;
using UnityEditor.XR.Management.Metadata;
using UnityEngine;
using UnityEngine.XR.Management;
using UnityEngine.XR.OpenXR;

namespace Arvr.Editor
{
    /// <summary>Menu ARVR > Enable VR / Disable VR: turns the OpenXR loader on or off for the Windows player and Play mode,
    /// with the common controller profiles. For a headset connected to this PC (Quest Link, SteamVR, Windows Mixed Reality).</summary>
    public static class VrSetup
    {
        const string Loader = "UnityEngine.XR.OpenXR.OpenXRLoader";
        const BuildTargetGroup Target = BuildTargetGroup.Standalone;

        static XRGeneralSettings Settings()
        {
            XRGeneralSettingsPerBuildTarget all;
            if (!EditorBuildSettings.TryGetConfigObject(XRGeneralSettings.k_SettingsKey, out all) || all == null)
            {
                all = ScriptableObject.CreateInstance<XRGeneralSettingsPerBuildTarget>();
                if (!AssetDatabase.IsValidFolder("Assets/XR")) AssetDatabase.CreateFolder("Assets", "XR");
                AssetDatabase.CreateAsset(all, "Assets/XR/XRGeneralSettingsPerBuildTarget.asset");
                EditorBuildSettings.AddConfigObject(XRGeneralSettings.k_SettingsKey, all, true);
            }
            if (!all.HasSettingsForBuildTarget(Target)) all.CreateDefaultSettingsForBuildTarget(Target);
            if (!all.HasManagerSettingsForBuildTarget(Target)) all.CreateDefaultManagerSettingsForBuildTarget(Target);
            EditorUtility.SetDirty(all);
            return all.SettingsForBuildTarget(Target);
        }

        [MenuItem("ARVR/Enable VR (headset on this PC)")]
        public static void Enable()
        {
            var general = Settings();
            var ok = XRPackageMetadataStore.AssignLoader(general.Manager, Loader, Target);
            general.InitManagerOnStart = true;
            var openxr = OpenXRSettings.GetSettingsForBuildTargetGroup(Target);
            int profiles = 0;
            if (openxr != null)
                foreach (var f in openxr.GetFeatures())
                {
                    var n = f.GetType().Name;
                    if (n.Contains("OculusTouchControllerProfile") || n.Contains("KHRSimpleControllerProfile") || n.Contains("HTCViveControllerProfile") ||
                        n.Contains("ValveIndexControllerProfile") || n.Contains("MetaQuestTouch") || n.Contains("MicrosoftMotionControllerProfile"))
                    { f.enabled = true; profiles++; EditorUtility.SetDirty(f); }
                }
            EditorUtility.SetDirty(general); EditorUtility.SetDirty(general.Manager); AssetDatabase.SaveAssets();
            Debug.Log($"ARVR VR enabled={ok} controllerProfiles={profiles}. Connect the headset, then press Play.");
        }

        [MenuItem("ARVR/Disable VR (desktop only)")]
        public static void Disable()
        {
            var general = Settings();
            XRPackageMetadataStore.RemoveLoader(general.Manager, Loader, Target);
            general.InitManagerOnStart = false;
            EditorUtility.SetDirty(general); EditorUtility.SetDirty(general.Manager); AssetDatabase.SaveAssets();
            Debug.Log("ARVR VR disabled: the room runs on the desktop.");
        }
    }
}
