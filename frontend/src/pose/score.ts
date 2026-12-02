/** Game score for motivation: points for repetitions and 0-3 stars for a session. It is a game, not a health measure.
 *  The same rules are used in Unity (Score.cs). */
export interface ScoredRep { label: string; counted: boolean }

export const POINTS_CORRECT = 10, POINTS_COUNTED = 5, STREAK_BONUS = 2;

export function points(reps: ScoredRep[]): number {
  let total = 0, streak = 0;
  for (const r of reps) {
    if (r.label === "acceptable") { total += POINTS_CORRECT + (streak > 0 ? STREAK_BONUS : 0); streak++; }
    else { streak = 0; if (r.counted) total += POINTS_COUNTED; }
  }
  return total;
}

/** Stars from the share of repetitions done correctly: 90% or more = 3, 60% or more = 2, at least one = 1. */
export function stars(correct: number, total: number): number {
  if (total <= 0 || correct <= 0) return 0;
  const share = correct / total;
  return share >= 0.9 ? 3 : share >= 0.6 ? 2 : 1;
}

export const starText = (n: number) => "★".repeat(n) + "☆".repeat(3 - n);
export const correctCount = (reps: ScoredRep[]) => reps.filter((r) => r.label === "acceptable").length;
