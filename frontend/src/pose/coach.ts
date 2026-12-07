import { MIN_CONFIDENCE } from "./angles";
import { LM, type Landmark } from "./types";
import type { Exercise } from "../types/api";

export type Side = "LEFT" | "RIGHT";

/** The same exercise measured on the chosen side of the body. */
export function withSide(ex: Exercise, side: Side): Exercise {
  return { ...ex, landmarks: ex.landmarks.map((n) => n.replace(/^(LEFT|RIGHT)_/, `${side}_`)) };
}

/** Trunk lean in degrees away from upright (hip centre to shoulder centre), or null if the torso is not clearly visible.
 *  Landmarks must be isotropic (same scale in x and y). A 2D estimate: leaning towards or away from the camera is not seen. */
export function torsoLean(lm: Landmark[] | null): number | null {
  if (!lm) return null;
  const need = [LM.L_SHOULDER, LM.R_SHOULDER, LM.L_HIP, LM.R_HIP];
  if (need.some((i) => !lm[i] || lm[i].visibility < MIN_CONFIDENCE)) return null;
  const dx = (lm[LM.L_SHOULDER].x + lm[LM.R_SHOULDER].x - lm[LM.L_HIP].x - lm[LM.R_HIP].x) / 2;
  const dy = (lm[LM.L_HIP].y + lm[LM.R_HIP].y - lm[LM.L_SHOULDER].y - lm[LM.R_SHOULDER].y) / 2; // positive when upright
  if (Math.hypot(dx, dy) < 1e-6) return null;
  return (Math.atan2(Math.abs(dx), dy) * 180) / Math.PI;
}

/** A posture warning for exercises where the trunk should stay upright, or "" when there is nothing to say. */
export function postureCue(ex: Exercise | null, lm: Landmark[] | null): string {
  const limit = ex?.upright_torso_max_deg;
  if (!limit) return "";
  const lean = torsoLean(lm);
  return lean !== null && lean > limit ? "Keep your back upright." : "";
}

/** Notices when the person is moving the other arm or leg than the one selected (both sides are measured; only the chosen one counts). */
export class SideWatch {
  private hist: { t: number; mine: number | null; other: number | null }[] = [];
  constructor(private side: Side, private windowMs = 3000) {}

  update(t: number, mine: number | null, other: number | null): string {
    this.hist.push({ t, mine, other });
    while (this.hist.length && t - this.hist[0].t > this.windowMs) this.hist.shift();
    const range = (k: "mine" | "other") => {
      const v = this.hist.map((h) => h[k]).filter((x): x is number => x !== null);
      return v.length < 5 ? 0 : Math.max(...v) - Math.min(...v);
    };
    const m = range("mine"), o = range("other");
    if (o >= 35 && m < 0.4 * o) {
      const want = this.side === "LEFT" ? "left" : "right", got = this.side === "LEFT" ? "right" : "left";
      return `Wrong side: you are moving your ${got} side, but ${want} is selected. Use your ${want} side (or end and choose ${got[0].toUpperCase() + got.slice(1)}).`;
    }
    return "";
  }
}
