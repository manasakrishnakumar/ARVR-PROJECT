import { useEffect, useState } from "react";
import { api, tokenStore } from "../services/api";
import type { ProgressPoint } from "../types/api";

const MIN_RANGE_DEG = 5; // smaller changes are within camera noise
const MIN_POINTS = 5; // percentage points of correct repetitions

type Trend = "better" | "worse" | "same";
export interface Line { trend: Trend; text: string }
export interface Comparison { previous: ProgressPoint | null; lines: Line[]; headline: string }

const trendOf = (diff: number, min: number): Trend => (diff >= min ? "better" : diff <= -min ? "worse" : "same");
const share = (p: ProgressPoint) => (p.total_reps ? Math.round((100 * (p.correct_reps ?? 0)) / p.total_reps) : null);

/** Compares a saved session with the one before it for the same exercise and side. Points are oldest first. */
export function compare(points: ProgressPoint[], sessionId: string): Comparison | null {
  const i = points.findIndex((p) => p.session_id === sessionId);
  if (i < 0) return null;
  const now = points[i];
  const previous = points.slice(0, i).reverse()
    .find((p) => p.exercise_id === now.exercise_id && (p.side ?? "left") === (now.side ?? "left")) ?? null;
  if (!previous) return { previous, lines: [], headline: "First saved session for this exercise on this side. Next time you will see a comparison." };

  const lines: Line[] = [];
  const a = share(previous), b = share(now);
  if (a != null && b != null) lines.push({ trend: trendOf(b - a, MIN_POINTS), text: `Correct repetitions: ${a}% → ${b}%` });
  if (previous.mean_rom_deg != null && now.mean_rom_deg != null) {
    const d = Math.round(now.mean_rom_deg - previous.mean_rom_deg);
    lines.push({ trend: trendOf(d, MIN_RANGE_DEG), text: `Movement range: ${previous.mean_rom_deg.toFixed(0)}° → ${now.mean_rom_deg.toFixed(0)}°` });
  }
  if (previous.pain != null && now.pain != null)
    lines.push({ trend: trendOf(previous.pain - now.pain, 1), text: `Pain: ${previous.pain}/10 → ${now.pain}/10` });

  const better = lines.filter((l) => l.trend === "better").length, worse = lines.filter((l) => l.trend === "worse").length;
  const headline = !lines.length ? "Not enough measured repetitions to compare." : better && !worse ? "You improved since last time." : worse && !better ? "A bit lower than last time. That is normal on some days."
    : better && worse ? "Mixed: some things improved, some did not." : "About the same as last time.";
  return { previous, lines, headline };
}

const MARK: Record<Trend, string> = { better: "▲ better", worse: "▼ lower", same: "● same" };

/** Shown after a session by a signed-in user. `version` changes when the session is updated (pain check-in). */
export default function SinceLastTime({ sessionId, version }: { sessionId: string; version?: unknown }) {
  const [result, setResult] = useState<Comparison | null>(null);
  useEffect(() => {
    if (!tokenStore.get()) return;
    let live = true;
    api.progress({}).then((r) => { if (live) setResult(compare(r.points, sessionId)); }).catch(() => { if (live) setResult(null); });
    return () => { live = false; };
  }, [sessionId, version]);

  if (!result) return null;
  const { previous, lines, headline } = result;
  return (
    <section className="card" aria-label="Compared with last time">
      <h3>Compared with last time</h3>
      <p><strong>{headline}</strong></p>
      {previous && (
        <>
          <ul>{lines.map((l) => <li key={l.text}>{l.text} <span className="muted">({MARK[l.trend]})</span></li>)}</ul>
          <p className="muted">Last session: {new Date(previous.started_at).toLocaleString()}, level {previous.level}. Keep the camera in the same place for a fair comparison.</p>
        </>
      )}
    </section>
  );
}
