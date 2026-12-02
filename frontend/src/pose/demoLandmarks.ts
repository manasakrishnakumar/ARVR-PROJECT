import { demoFigure } from "./demoFigure";
import type { Landmark } from "./types";

/** The demonstration figure as 33 landmarks (the layout the 3D avatars draw), or null for an exercise without a demo. */
export function demoLandmarks(exerciseId: string, progress: number, side: "LEFT" | "RIGHT"): Landmark[] | null {
  const f = demoFigure(exerciseId, progress);
  if (!f) return null;
  const lm: Landmark[] = Array.from({ length: 33 }, () => ({ x: f.head.x, y: f.head.y, z: 0, visibility: 1 }));
  const mirror = side === "RIGHT" && f.view === "front";
  [0, 1].forEach((k) => {
    const offset = (k === 0) === (side === "RIGHT") ? 1 : 0; // the moving limbs go to the chosen side
    const pts = [...f.arms[k], ...f.legs[k]]; // shoulder, elbow, wrist, hip, knee, ankle
    [11, 13, 15, 23, 25, 27].forEach((base, j) => {
      lm[base + offset] = { x: mirror ? 1 - pts[j].x : pts[j].x, y: pts[j].y, z: f.view === "side" && k === 1 ? 0.08 : 0, visibility: 1 };
    });
  });
  return lm;
}
