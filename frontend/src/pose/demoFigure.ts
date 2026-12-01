/** Demonstration figures that show a person HOW to do each exercise (drawn from joint directions, not recorded motion).
 *  Directions are in degrees: limbs measured from straight down, positive = forward (side view, facing right) or outward
 *  (front view); the trunk from straight up, positive = leaning forward. Illustrative, not a clinical reference.
 *  The same table is used in Unity (DemoFigure.cs). */
export type View = "side" | "front";
/** [trunk, thighA, shinA, thighB, shinB, upperArmA, forearmA, upperArmB, forearmB]; A is the exercising side. */
export type Pose = [number, number, number, number, number, number, number, number, number];
export interface Demo { view: View; start: Pose; end: Pose; chair?: boolean; floorArms?: boolean }

export const DEMOS: Record<string, Demo> = {
  elbow_flexion: { view: "side", start: [0, 0, 0, 0, 0, 0, 20, 0, 5], end: [0, 0, 0, 0, 0, 0, 130, 0, 5] },
  shoulder_flexion: { view: "side", start: [0, 0, 0, 0, 0, 20, 20, 0, 5], end: [0, 0, 0, 0, 0, 100, 100, 0, 5] },
  shoulder_extension: { view: "side", start: [0, 0, 0, 0, 0, -10, -10, 0, 5], end: [0, 0, 0, 0, 0, -45, -45, 0, 5] },
  shoulder_abduction: { view: "front", start: [0, 4, 4, 4, 4, 20, 20, 8, 8], end: [0, 4, 4, 4, 4, 90, 90, 8, 8] },
  arm_raise_overhead: { view: "front", start: [0, 4, 4, 4, 4, 30, 30, 8, 8], end: [0, 4, 4, 4, 4, 150, 150, 8, 8] },
  hip_flexion: { view: "side", start: [0, 3, 0, 0, 0, 5, 10, 0, 5], end: [0, 80, 0, 0, 0, 5, 10, 0, 5] },
  hip_abduction: { view: "front", start: [0, 4, 4, 4, 4, 10, 10, 10, 10], end: [0, 30, 30, 4, 4, 10, 10, 10, 10] },
  knee_flexion: { view: "side", start: [0, 0, -10, 0, 0, 5, 10, 0, 5], end: [0, 0, -90, 0, 0, 5, 10, 0, 5] },
  knee_extension_seated: { view: "side", chair: true, start: [0, 90, 5, 90, 5, 15, 60, 15, 60], end: [0, 90, 75, 90, 5, 15, 60, 15, 60] },
  sit_to_stand: { view: "side", chair: true, start: [5, 5, -5, 5, -5, 10, 15, 10, 15], end: [20, 85, 0, 85, 0, 45, 60, 45, 60] },
  squat: { view: "side", start: [5, 5, 0, 5, 0, 10, 15, 10, 15], end: [40, 65, -30, 65, -30, 80, 85, 80, 85] },
  lunge: { view: "side", start: [0, 25, 0, -25, -25, 5, 15, 5, 15], end: [5, 75, -15, -10, -80, 5, 15, 5, 15] },
  push_up: { view: "side", floorArms: true, start: [78, -70, -70, -70, -70, 0, 5, 0, 5], end: [86, -84, -84, -84, -84, -55, 45, -55, 45] },
};

export interface Point { x: number; y: number }
export interface Figure { head: Point; neck: Point; hip: Point; legs: Point[][]; arms: Point[][]; floor: number; view: View; chair: boolean }

const LEN = { trunk: 0.28, thigh: 0.2, shin: 0.2, upper: 0.15, fore: 0.14 };
const FLOOR = 0.93;
const move = (p: Point, deg: number, len: number, sign = 1): Point => {
  const r = (deg * Math.PI) / 180;
  return { x: p.x + sign * Math.sin(r) * len, y: p.y + Math.cos(r) * len };
};

/** The figure at `progress` (0 = start position, 1 = end position), in a 0..1 square with y downward. */
export function demoFigure(exerciseId: string, progress: number): Figure | null {
  const d = DEMOS[exerciseId];
  if (!d) return null;
  const t = Math.max(0, Math.min(1, progress));
  const [trunk, thighA, shinA, thighB, shinB, upA, foreA, upB, foreB] = d.start.map((v, i) => v + t * (d.end[i] - v));
  const front = d.view === "front";
  const hip: Point = { x: 0.5, y: 0.5 };
  const rad = (trunk * Math.PI) / 180;
  const neck = { x: hip.x + Math.sin(rad) * LEN.trunk, y: hip.y - Math.cos(rad) * LEN.trunk };
  const head = { x: neck.x + Math.sin(rad) * 0.08, y: neck.y - Math.cos(rad) * 0.08 };
  const half = front ? 0.07 : 0.012; // shoulders and hips are apart in the front view
  const leg = (thigh: number, shin: number, sign: number) => {
    const h = { x: hip.x + sign * half * 0.8, y: hip.y };
    const knee = move(h, thigh, LEN.thigh, front ? sign : 1);
    return [h, knee, move(knee, shin, LEN.shin, front ? sign : 1)];
  };
  const arm = (up: number, fore: number, sign: number) => {
    const s = { x: neck.x + sign * half, y: neck.y + 0.02 };
    const elbow = move(s, up, LEN.upper, front ? sign : 1);
    return [s, elbow, move(elbow, fore, LEN.fore, front ? sign : 1)];
  };
  // front view faces the viewer: the exercising (left) side appears on the right of the picture
  const legs = [leg(thighA, shinA, 1), leg(thighB, shinB, -1)];
  const arms = [arm(upA, foreA, 1), arm(upB, foreB, -1)];
  // stand the figure on the floor: the lowest foot (or, for the push-up, the hands) touches it
  const lowest = d.floorArms ? arms[0][2].y : Math.max(legs[0][2].y, legs[1][2].y);
  const dy = FLOOR - lowest;
  const shift = (p: Point) => ({ x: p.x, y: p.y + dy });
  return { head: shift(head), neck: shift(neck), hip: shift(hip), legs: legs.map((l) => l.map(shift)), arms: arms.map((a) => a.map(shift)),
           floor: FLOOR, view: d.view, chair: !!d.chair };
}
