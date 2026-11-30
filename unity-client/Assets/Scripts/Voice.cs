using System;
using System.Diagnostics;
using UnityEngine;

namespace Arvr
{
    /// <summary>Spoken cues on Windows through the built-in speech synthesiser: one hidden PowerShell process reads lines from its input
    /// and speaks them. The text is passed as data on standard input, never as part of a command. Does nothing on other systems.</summary>
    public class Voice : IDisposable
    {
        const float MinGapSeconds = 2.5f;
        const string Script = "Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; " +
                              "while (($line = [Console]::In.ReadLine()) -ne $null) { $s.SpeakAsyncCancelAll(); [void]$s.SpeakAsync($line) }";
        Process process;
        float lastSpoken = -10f; string lastText = "";
        public string Error { get; private set; }

        /// <summary>True when a new cue should be spoken: not empty, not a repeat, and not too soon after the previous one.</summary>
        public static bool ShouldSpeak(string text, string previous, float secondsSince) =>
            !string.IsNullOrWhiteSpace(text) && (text != previous || secondsSince > 3f * MinGapSeconds) && secondsSince >= MinGapSeconds;

        public void Say(string text)
        {
            if (Application.platform != RuntimePlatform.WindowsEditor && Application.platform != RuntimePlatform.WindowsPlayer) return;
            var now = Time.realtimeSinceStartup;
            if (!ShouldSpeak(text, lastText, now - lastSpoken)) return;
            try
            {
                if (process == null || process.HasExited)
                    process = Process.Start(new ProcessStartInfo("powershell.exe", "-NoProfile -NonInteractive -Command \"" + Script + "\"")
                    { UseShellExecute = false, CreateNoWindow = true, RedirectStandardInput = true });
                process.StandardInput.WriteLine(text.Replace('\r', ' ').Replace('\n', ' '));
                lastSpoken = now; lastText = text;
            }
            catch (Exception e) { Error = "Voice is not available: " + e.Message; }
        }

        public void Dispose()
        {
            try { if (process != null && !process.HasExited) { process.StandardInput.Close(); if (!process.WaitForExit(500)) process.Kill(); } }
            catch (Exception) { /* the process is already gone */ }
            process = null;
        }
    }
}
