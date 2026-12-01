/** Session flow: countdown, then each set of repetitions, with rest between sets. Pure functions of the time passed in,
 *  so the flow can be tested without a clock. The backend keeps counting across sets; a set ends when set x target is reached. */
export type Stage = "countdown" | "work" | "rest" | "done";

export interface Plan { sets: number; restS: number; stage: Stage; set: number; since: number; started: number; ended: number | null }

export const COUNTDOWN_S = 3;

export function startPlan(sets: number, restS: number, now: number): Plan {
  return { sets, restS, stage: "countdown", set: 1, since: now, started: now, ended: null };
}

/** The plan after this moment; returns the same object when nothing changes. Times are in milliseconds. */
export function tickPlan(p: Plan, countedReps: number, targetReps: number, now: number): Plan {
  const inStage = (now - p.since) / 1000;
  if (p.stage === "countdown" && inStage >= COUNTDOWN_S) return { ...p, stage: "work", since: now };
  if (p.stage === "work" && targetReps > 0 && countedReps >= p.set * targetReps) {
    return p.set >= p.sets ? { ...p, stage: "done", since: now, ended: now } : { ...p, stage: "rest", since: now };
  }
  if (p.stage === "rest" && inStage >= p.restS) return { ...p, stage: "countdown", set: p.set + 1, since: now };
  return p;
}

/** Whole seconds left in a countdown or rest, 0 otherwise. */
export function secondsLeft(p: Plan, now: number): number {
  const length = p.stage === "countdown" ? COUNTDOWN_S : p.stage === "rest" ? p.restS : 0;
  return length ? Math.max(0, Math.ceil(length - (now - p.since) / 1000)) : 0;
}

/** Repetitions done in the current set. */
export function repsThisSet(p: Plan | null, countedReps: number, targetReps: number): number {
  return p && p.sets > 1 ? Math.max(0, countedReps - (p.set - 1) * targetReps) : countedReps;
}

export function clock(seconds: number): string {
  const s = Math.max(0, Math.floor(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}
