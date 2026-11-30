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
