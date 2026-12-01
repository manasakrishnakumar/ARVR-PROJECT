using UnityEngine;

namespace Arvr
{
    /// <summary>Level locks in Unity (which is used without an account): level n+1 opens after two sessions done correctly at level n with a
    /// real camera. The backend decides whether a session was correct ("passed"). Stored on this computer.</summary>
    public static class LevelLock
    {
        public const int PassesNeeded = 2;
        public static string Key(string exerciseId, int level) => $"arvr.pass.{exerciseId}.{level}";
        public static int Passes(string exerciseId, int level) => PlayerPrefs.GetInt(Key(exerciseId, level), 0);

        /// <summary>The highest level that may be chosen, given the number of correct sessions at each level.</summary>
        public static int Unlocked(System.Func<int, int> passesAtLevel, int highest = 3)
        {
            int level = 1;
            while (level < highest && passesAtLevel(level) >= PassesNeeded) level++;
            return level;
        }

        public static int Unlocked(string exerciseId) => Unlocked(l => Passes(exerciseId, l));

        public static void RecordPass(string exerciseId, int level)
        {
            PlayerPrefs.SetInt(Key(exerciseId, level), Passes(exerciseId, level) + 1);
            PlayerPrefs.Save();
        }
    }
}
