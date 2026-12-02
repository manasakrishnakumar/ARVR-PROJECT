import { points, starText, stars, correctCount, type ScoredRep } from "./score";
import type { StateMsg } from "../services/analysisSocket";

export const VR_COLOURS: Record<string, string> = { good: "#4ade80", go: "#fbbf24", warn: "#f87171", unknown: "#cbd5e1" };
const WORDS: Record<string, string> = { good: "CORRECT", go: "KEEP GOING", warn: "FIX THIS", unknown: "CAN'T SEE YOU" };

export interface VrHud { colour: string; title: string; lines: string[] }

/** What the panel inside the headset shows. */
export function vrHud(running: boolean, exercise: string, live: StateMsg | null, posture: string, target: number, reps: ScoredRep[]): VrHud {
  if (!running) return { colour: VR_COLOURS.unknown, title: exercise || "Choose an exercise", lines: ["Copy the yellow trainer.", "Trigger: start the demo", "Grip: next exercise"] };
  const level = posture ? "warn" : live?.coach_level || "unknown";
  const correct = correctCount(reps);
  return { colour: VR_COLOURS[level] ?? VR_COLOURS.unknown, title: WORDS[level] ?? WORDS.unknown,
           lines: [posture || live?.coach_text || "Start moving.", `Reps ${live?.counted_reps ?? 0} / ${target || "-"}   ${starText(stars(correct, reps.length))} ${points(reps)} points`, "Trigger: end session"] };
}
