namespace Arvr
{
    /// <summary>Game score for motivation, the same rules as the web app (score.ts). It is a game, not a health measure.</summary>
    public class Score
    {
        public const int PointsCorrect = 10, PointsCounted = 5, StreakBonus = 2;
        public int Points { get; private set; }
        public int Correct { get; private set; }
        public int Total { get; private set; }
        int streak;

        public void Add(bool correct, bool counted)
        {
            Total++;
            if (correct) { Points += PointsCorrect + (streak > 0 ? StreakBonus : 0); streak++; Correct++; }
            else { streak = 0; if (counted) Points += PointsCounted; }
        }

        /// <summary>90% or more correct = 3 stars, 60% or more = 2, at least one = 1.</summary>
        public static int Stars(int correct, int total)
        {
            if (total <= 0 || correct <= 0) return 0;
            float share = (float)correct / total;
            return share >= 0.9f ? 3 : share >= 0.6f ? 2 : 1;
        }

        public static string StarText(int stars) => new string('★', stars) + new string('☆', 3 - stars);
        public string Summary => $"{StarText(Stars(Correct, Total))}  {Points} points";
    }
}
