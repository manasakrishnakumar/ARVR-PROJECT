import { points, starText, stars } from "../pose/score";
import type { RepMsg, StateMsg } from "../services/analysisSocket";

const STATUS: Record<string, [string, string]> = {
  good: ["✔", "CORRECT"], go: ["➜", "KEEP GOING"], warn: ["✖", "FIX THIS"], unknown: ["?", "CAN'T SEE YOU"],
};

interface Props { live: StateMsg | null; posture: string; running: boolean; requiredFraction: number; reps: RepMsg[] }

/** The big "am I doing it right?" panel: verdict now, what to change, how far into the target range, and how the last repetition went. */
export default function LiveFeedback({ live, posture, running, requiredFraction, reps }: Props) {
  if (!running) return null;
  const level = posture ? "warn" : live?.coach_level || "unknown";
  const [icon, word] = STATUS[level] ?? STATUS.unknown;
  const suggestion = posture || live?.coach_text || "Start moving so I can see your range.";
  const reach = live?.calibrating || live?.progress == null ? 0 : Math.max(0, live.progress / (requiredFraction || 1));
  const correct = reps.filter((r) => r.label === "acceptable").length;
  const last = reps[reps.length - 1];
  const lastOk = last?.label === "acceptable";
  return (
    <section className={`feedback-panel coach-${level}`} aria-live="polite">
      <div className="verdict"><span aria-hidden="true">{icon}</span> {word}</div>
      <div className="suggestion" role="status">{suggestion}</div>
      <div className="reach" aria-label={`${Math.round(Math.min(reach, 1) * 100)} percent of the target range`}>
        <div style={{ width: `${Math.min(reach, 1) * 100}%` }} />
        <span>{live?.calibrating ? "Learning your range..." : reach >= 1 ? "Target reached" : `${Math.round(reach * 100)}% of the way to the target`}</span>
      </div>
      {last && <div className={lastOk ? "lastrep ok" : "lastrep bad"}>{lastOk ? "✔" : "✖"} Repetition {last.index}: {lastOk ? "correct" : "not correct"}. {last.feedback}</div>}
      {last?.ml && <div className="ml" title={last.ml.note}>{last.ml.text} <small>(experimental; the rules decide)</small></div>}
      <div className="tally">Correct: <strong>{correct}</strong> · Needs work: <strong>{reps.length - correct}</strong></div>
      <div className="score" aria-label="Score"><span aria-hidden="true">{starText(stars(correct, reps.length))}</span> <strong>{points(reps)}</strong> points</div>
    </section>
  );
}
