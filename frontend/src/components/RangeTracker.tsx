import { ChartCard, TrendLines } from "./Charts";
import type { ProgressPoint } from "../types/api";

export interface SideCompare { exercise: string; left: number | null; right: number | null; differencePct: number | null }

const romsOf = (pts: ProgressPoint[], side: string) => pts.filter((p) => (p.side ?? "left") === side && p.mean_rom_deg != null).map((p) => p.mean_rom_deg as number);

/** Latest average range of motion on each side, per exercise, and how far apart they are (share of the larger one). */
export function compareSides(points: ProgressPoint[]): SideCompare[] {
  const ids = [...new Set(points.map((p) => p.exercise_id))];
  return ids.map((exercise) => {
    const mine = points.filter((p) => p.exercise_id === exercise);
    const last = (v: number[]) => (v.length ? v[v.length - 1] : null);
    const left = last(romsOf(mine, "left")), right = last(romsOf(mine, "right"));
    const differencePct = left != null && right != null && Math.max(left, right) > 0 ? (Math.abs(left - right) / Math.max(left, right)) * 100 : null;
    return { exercise, left, right, differencePct };
  });
}

/** Chart data: one row per session number of each side. */
export function rangeSeries(points: ProgressPoint[], exercise: string): Record<string, number | null>[] {
  const mine = points.filter((p) => p.exercise_id === exercise);
  const l = romsOf(mine, "left"), r = romsOf(mine, "right");
  return Array.from({ length: Math.max(l.length, r.length) }, (_, i) => ({ n: i + 1, left: l[i] ?? null, right: r[i] ?? null }));
}

export default function RangeTracker({ points, name }: { points: ProgressPoint[]; name: (id: string) => string }) {
  const rows = compareSides(points);
  if (rows.length === 0) return null;
  return (
    <>
      <h2>Range of motion over time</h2>
      <div className="grid3">
        {rows.map((r) => (
          <ChartCard key={r.exercise} title={name(r.exercise)} description="Average movement per repetition, session by session">
            <TrendLines data={rangeSeries(points, r.exercise)} lines={[{ key: "left", name: "Left (°)", color: "#2dd4bf" }, { key: "right", name: "Right (°)", color: "#fbbf24" }]} />
          </ChartCard>
        ))}
      </div>
      <h2>Left and right comparison</h2>
      <div className="table-wrap">
        <table className="angles">
          <thead><tr><th>Exercise</th><th>Left, latest (°)</th><th>Right, latest (°)</th><th>Difference</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.exercise}><td>{name(r.exercise)}</td><td>{r.left?.toFixed(0) ?? "not done"}</td><td>{r.right?.toFixed(0) ?? "not done"}</td>
                <td>{r.differencePct == null ? "do both sides to compare" : `${r.differencePct.toFixed(0)}% (${(r.left as number) >= (r.right as number) ? "left" : "right"} moves further)`}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted">Camera estimates of the average movement per repetition. Camera position changes them, so compare sessions recorded the same way. Not a diagnosis.</p>
    </>
  );
}
