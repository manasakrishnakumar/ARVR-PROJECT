import type { Figure, Point } from "./demoFigure";

export type Vec3 = [number, number, number];
const SCALE = 2.0; // the 0..1 drawing square becomes about a 1.7 m tall person
const DISTANCE = 2.0; // metres in front of the viewer

/** Turns a demonstration figure into joints and bones in metres, standing on the floor (y = 0) 2 m ahead. A side-view figure is
 *  seen from the side, with its two legs and arms a little apart in depth. */
export function figureTo3D(f: Figure): { joints: { at: Vec3; size: number; moving: boolean }[]; bones: { from: Vec3; to: Vec3; moving: boolean }[] } {
  const at = (p: Point, depth = 0): Vec3 => [(p.x - 0.5) * SCALE, (f.floor - p.y) * SCALE, -DISTANCE + depth];
  const joints = [{ at: at(f.head), size: 0.11, moving: false }];
  const bones = [{ from: at(f.hip), to: at(f.neck), moving: false }];
  for (const limbs of [f.legs, f.arms]) {
    limbs.forEach((pts, side) => {
      const depth = f.view === "side" ? (side === 0 ? 0.12 : -0.12) : 0;
      pts.forEach((p) => joints.push({ at: at(p, depth), size: 0.045, moving: side === 0 }));
      for (let i = 1; i < pts.length; i++) bones.push({ from: at(pts[i - 1], depth), to: at(pts[i], depth), moving: side === 0 });
    });
  }
  return { joints, bones };
}
