import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import ExerciseDemo from "../components/ExerciseDemo";
import ImmersiveTrainer from "../components/ImmersiveTrainer";
import { DEMOS, demoFigure, type Point } from "./demoFigure";
import { figureTo3D } from "./figure3d";
import type { Exercise } from "../types/api";

const files = import.meta.glob("../../../backend/app/exercises/definitions/*.json", { eager: true }) as Record<string, { default: Exercise }>;
const all = Object.values(files).map((m) => m.default);
const angle = (a: Point, b: Point, c: Point) => {
  const u = [a.x - b.x, a.y - b.y], v = [c.x - b.x, c.y - b.y];
  return (Math.acos((u[0] * v[0] + u[1] * v[1]) / Math.hypot(...u) / Math.hypot(...v)) * 180) / Math.PI;
};

describe("demonstration figures", () => {
  it("exist for every exercise in the library", () => expect(all.filter((e) => !DEMOS[e.id]).map((e) => e.id)).toEqual([]));

  it.each(all.map((e) => [e.id, e] as const))("%s moves its joint the right way, close to the defined angles", (id, ex) => {
    const measure = (p: number) => {
      const f = demoFigure(id, p)!;
      const pick = (n: string) => ({ SHOULDER: f.arms[0][0], ELBOW: f.arms[0][1], WRIST: f.arms[0][2], HIP: f.legs[0][0], KNEE: f.legs[0][1], ANKLE: f.legs[0][2] })[n.replace(/^(LEFT|RIGHT)_/, "") as "HIP"];
      const [a, b, c] = ex.landmarks.map(pick);
      return angle(a, b, c);
    };
    const start = measure(0), end = measure(1);
    expect(Math.sign(end - start)).toBe(Math.sign(ex.target_angle_deg - ex.start_angle_deg));
    expect(Math.abs(start - ex.start_angle_deg)).toBeLessThan(25);
    expect(Math.abs(end - ex.target_angle_deg)).toBeLessThan(25);
  });

  it("keeps the figure on the floor and inside the picture", () => {
    for (const id of Object.keys(DEMOS)) {
      for (const p of [0, 0.5, 1]) {
        const f = demoFigure(id, p)!;
        for (const pt of [f.head, f.hip, ...f.legs.flat(), ...f.arms.flat()]) {
          expect(pt.x).toBeGreaterThan(0); expect(pt.x).toBeLessThan(1); expect(pt.y).toBeGreaterThan(-0.05); expect(pt.y).toBeLessThan(1);
        }
      }
    }
  });

  it("becomes a life-size 3D trainer two metres ahead", () => {
    const { joints, bones } = figureTo3D(demoFigure("elbow_flexion", 0)!);
    expect(joints.length).toBe(13); expect(bones.length).toBe(9);
    const heights = joints.map((j) => j.at[1]);
    expect(Math.min(...heights)).toBeCloseTo(0, 1); expect(Math.max(...heights)).toBeGreaterThan(1.3); expect(Math.max(...heights)).toBeLessThan(2);
    expect(joints[0].at[2]).toBe(-2);
  });

  it("shows the demo and explains when immersive AR is not available", async () => {
    const ex = all.find((e) => e.id === "squat")!;
    render(<><ExerciseDemo exercise={ex} /><ImmersiveTrainer exercise={ex} /></>);
    expect(screen.getByRole("img", { name: /How to do Squat/ })).toBeTruthy();
    expect(await screen.findByText(/no immersive AR/)).toBeTruthy();
    expect((screen.getByRole("button", { name: "Place trainer in my room" }) as HTMLButtonElement).disabled).toBe(true);
  });
});
