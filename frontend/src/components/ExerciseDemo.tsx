import { useEffect, useState } from "react";
import { motionOk } from "../motion";
import { demoFigure, type Point } from "../pose/demoFigure";
import type { Exercise } from "../types/api";

const PERIOD_S = 5;

/** Animated "this is how you do it" figure: moves from the start position to the end position and back, showing the current step. */
export default function ExerciseDemo({ exercise }: { exercise: Exercise }) {
  const [seconds, setSeconds] = useState(0);
  const [playing, setPlaying] = useState(motionOk());
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(() => setSeconds((s) => s + 0.08), 80);
    return () => window.clearInterval(id);
  }, [playing]);
  // 0-1.8 s move out, 1.8-2.8 hold, 2.8-4.6 return, then rest
  const t = seconds % PERIOD_S;
  const progress = t < 1.8 ? t / 1.8 : t < 2.8 ? 1 : t < 4.6 ? 1 - (t - 2.8) / 1.8 : 0;
  const step = t < 1.8 ? "moving_out" : t < 2.8 ? "target" : t < 4.6 ? "returning" : "rest";
  const figure = demoFigure(exercise.id, playing ? progress : 1);
  if (!figure) return null;
  const caption = exercise.phases?.find((p) => p.name === (playing ? step : "moving_out"))?.description;
  const line = (pts: Point[], key: string, colour: string) => (
    <polyline key={key} points={pts.map((p) => `${p.x * 100},${p.y * 100}`).join(" ")} fill="none" stroke={colour} strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
  );
  return (
    <figure className="demo">
      <svg viewBox="0 0 100 100" role="img" aria-label={`How to do ${exercise.name}`}>
        <line x1="5" y1={figure.floor * 100 + 1.5} x2="95" y2={figure.floor * 100 + 1.5} stroke="#64748b" strokeWidth="1" />
        {figure.chair && <path d={`M30 ${figure.floor * 100} V55 M30 73 H52 V${figure.floor * 100}`} fill="none" stroke="#64748b" strokeWidth="1.6" />}
        {line(figure.legs[1], "legB", "#94a3b8")}{line(figure.arms[1], "armB", "#94a3b8")}
        {line([figure.hip, figure.neck], "trunk", "#2dd4bf")}
        {line(figure.legs[0], "legA", "#fbbf24")}{line(figure.arms[0], "armA", "#fbbf24")}
        <circle cx={figure.head.x * 100} cy={figure.head.y * 100} r="5" fill="#2dd4bf" />
      </svg>
      <figcaption>
        <strong>{caption}</strong>
        <span className="muted">{figure.view === "side" ? "Seen from the side" : "Seen from the front"} · yellow = the side that moves</span>
        <button type="button" onClick={() => setPlaying((p) => !p)}>{playing ? "Pause demo" : "Play demo"}</button>
      </figcaption>
    </figure>
  );
}
