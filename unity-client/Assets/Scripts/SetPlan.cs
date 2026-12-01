using UnityEngine;

namespace Arvr
{
    /// <summary>Session flow: countdown, then each set of repetitions, with rest between sets (the same logic as the web app).
    /// Time is passed in, so it can be tested without a clock. The backend keeps counting across sets; a set ends when set x target is reached.</summary>
    public class SetPlan
    {
        public enum Stage { Countdown, Work, Rest, Done }
        public const float CountdownSeconds = 3f;
        public readonly int Sets; public readonly float RestSeconds;
        public Stage Current { get; private set; } = Stage.Countdown;
        public int Set { get; private set; } = 1;
        readonly float started; float since, ended = -1f;

        public SetPlan(int sets, float restSeconds, float now) { Sets = Mathf.Max(1, sets); RestSeconds = restSeconds; started = since = now; }

        public void Tick(int countedReps, int targetReps, float now)
        {
            if (Current == Stage.Countdown && now - since >= CountdownSeconds) Go(Stage.Work, now);
            else if (Current == Stage.Work && targetReps > 0 && countedReps >= Set * targetReps)
            {
                if (Set >= Sets) { Go(Stage.Done, now); ended = now; } else Go(Stage.Rest, now);
            }
            else if (Current == Stage.Rest && now - since >= RestSeconds) { Set++; Go(Stage.Countdown, now); }
        }

        void Go(Stage next, float now) { Current = next; since = now; }

        /// <summary>Whole seconds left in a countdown or rest, 0 otherwise.</summary>
        public int SecondsLeft(float now)
        {
            float length = Current == Stage.Countdown ? CountdownSeconds : Current == Stage.Rest ? RestSeconds : 0f;
            return length > 0f ? Mathf.Max(0, Mathf.CeilToInt(length - (now - since))) : 0;
        }

        /// <summary>Seconds since the current stage began.</summary>
        public float InStage(float now) => now - since;

        public float Elapsed(float now) => (ended >= 0f ? ended : now) - started;
        public int RepsThisSet(int countedReps, int targetReps) => Sets > 1 ? Mathf.Max(0, countedReps - (Set - 1) * targetReps) : countedReps;
        public static string Clock(float seconds) { int s = Mathf.Max(0, (int)seconds); return $"{s / 60}:{s % 60:00}"; }

        public string Headline(float now) =>
            Current == Stage.Countdown ? $"Get ready: {SecondsLeft(now)}" : Current == Stage.Rest ? $"Rest: {SecondsLeft(now)} s" : Current == Stage.Done ? "All sets done" : "Go!";
    }
}
