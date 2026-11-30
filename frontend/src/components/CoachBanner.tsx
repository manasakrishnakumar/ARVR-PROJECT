import type { StateMsg } from "../services/analysisSocket";

/** The live cue shown while the person is moving. A posture warning takes priority over the movement cue. */
export default function CoachBanner({ live, posture, running }: { live: StateMsg | null; posture: string; running: boolean }) {
  if (!running) return null;
  const level = posture ? "warn" : live?.coach_level || "unknown";
  const text = posture || live?.coach_text || "Waiting for your first movement...";
  return <p className={`coach coach-${level}`} role="status" aria-live="polite">{text}</p>;
}
