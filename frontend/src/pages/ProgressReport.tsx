import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import RangeTracker from "../components/RangeTracker";
import { useExercises } from "../hooks/useExercises";
import { starText, stars } from "../pose/score";
import { api } from "../services/api";
import type { ProgressPoint } from "../types/api";

export interface Row { exercise: string; sessions: number; reps: number; quality: number | null; romFirst: number | null; romLatest: number | null; level: number; painLatest: number | null; stars: number }

const mean = (v: number[]) => (v.length ? v.reduce((a, b) => a + b, 0) / v.length : null);

/** One line per exercise from the saved sessions (oldest first). */
export function summarise(pointsList: ProgressPoint[]): Row[] {
  const by = new Map<string, ProgressPoint[]>();
  for (const p of pointsList) by.set(p.exercise_id, [...(by.get(p.exercise_id) ?? []), p]);
  return [...by.entries()].map(([exercise, list]) => {
    const rom = list.map((p) => p.mean_rom_deg).filter((x): x is number => x != null);
    const pain = list.map((p) => p.pain).filter((x): x is number => x != null);
    const correct = list.reduce((a, p) => a + (p.correct_reps ?? 0), 0), total = list.reduce((a, p) => a + (p.total_reps ?? 0), 0);
    return {
      exercise, sessions: list.length, reps: list.reduce((a, p) => a + (p.counted_reps ?? 0), 0),
      quality: mean(list.map((p) => p.quality).filter((x): x is number => x != null)),
      romFirst: rom[0] ?? null, romLatest: rom[rom.length - 1] ?? null, level: list[list.length - 1].level,
      painLatest: pain.length ? pain[pain.length - 1] : null, stars: stars(correct, total),
    };
  });
}

const n = (x: number | null, d = 0) => (x == null ? "not recorded" : x.toFixed(d));

export default function ProgressReport() {
  const { user, loading } = useAuth();
  const { exercises } = useExercises();
  const [data, setData] = useState<ProgressPoint[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { if (user) api.progress({}).then((r) => setData(r.points)).catch((e: Error) => setError(e.message)); }, [user]);

  if (loading) return <p className="muted">Loading...</p>;
  if (!user) return <section className="card"><h1>Progress report</h1><p>Sign in to make a report from your saved sessions. Guest and demo sessions are not saved.</p><Link className="btn primary" to="/account">Sign in</Link></section>;
  const name = (id: string) => exercises.find((e) => e.id === id)?.name ?? id.replace(/_/g, " ");
  const rows = summarise(data ?? []);
  return (
    <section className="card report">
      <h1>Progress report</h1>
      <p>Account: <strong>{user.username}</strong> · Made on {new Date().toLocaleDateString()}</p>
      <p className="notice">Experimental measurements from a research prototype using a single camera. Not a medical record or a clinical assessment.</p>
      {error && <p className="error" role="alert">Could not load your sessions: {error}</p>}
      {data && rows.length === 0 && <p className="muted">No saved camera sessions yet. Do a session while signed in, then come back.</p>}
      {rows.length > 0 && (
        <>
          <div className="no-print"><button className="primary" onClick={() => window.print()}>Save as PDF / print</button> <span className="muted">In the print window choose "Save as PDF".</span></div>
          <h2>Summary by exercise</h2>
          <div className="table-wrap">
            <table className="angles">
              <thead><tr><th>Exercise</th><th>Sessions</th><th>Reps</th><th>Average score (0-1)</th><th>Range first (°)</th><th>Range latest (°)</th><th>Level</th><th>Latest pain (0-10)</th><th>Stars</th></tr></thead>
              <tbody>{rows.map((r) => <tr key={r.exercise}><td>{name(r.exercise)}</td><td>{r.sessions}</td><td>{r.reps}</td><td>{n(r.quality, 2)}</td><td>{n(r.romFirst)}</td><td>{n(r.romLatest)}</td><td>{r.level}</td><td>{n(r.painLatest)}</td><td aria-label={`${r.stars} of 3 stars`}>{starText(r.stars)}</td></tr>)}</tbody>
            </table>
          </div>
          <RangeTracker points={data ?? []} name={name} />
          <h2>Sessions</h2>
          <div className="table-wrap">
            <table className="angles">
              <thead><tr><th>Date</th><th>Exercise</th><th>Level</th><th>Reps / target</th><th>Correct</th><th>Range (°)</th><th>Pain</th></tr></thead>
              <tbody>{(data ?? []).slice().reverse().map((p) => <tr key={p.session_id}><td>{new Date(p.started_at).toLocaleString()}</td><td>{name(p.exercise_id)}</td><td>{p.level}</td><td>{p.counted_reps ?? 0} / {p.target_reps ?? "-"}</td><td>{p.correct_reps ?? 0} of {p.total_reps ?? 0}</td><td>{n(p.mean_rom_deg ?? null)}</td><td>{p.pain ?? "-"}</td></tr>)}</tbody>
            </table>
          </div>
          <p className="muted">Physiotherapist notes: ______________________________________________</p>
        </>
      )}
    </section>
  );
}
