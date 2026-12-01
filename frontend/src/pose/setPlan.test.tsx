import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import HowTo, { cameraTip } from "../components/HowTo";
import { clock, repsThisSet, secondsLeft, startPlan, tickPlan } from "./setPlan";
import type { Exercise } from "../types/api";

describe("set plan", () => {
  it("counts down, works, rests between sets and finishes after the last set", () => {
    let p = startPlan(2, 30, 0);
    expect(secondsLeft(p, 500)).toBe(3);
    expect(tickPlan(p, 0, 5, 2000)).toBe(p);
    p = tickPlan(p, 0, 5, 3000);
    expect(p.stage).toBe("work");
    p = tickPlan(p, 5, 5, 20000);
    expect(p.stage).toBe("rest");
    expect(secondsLeft(p, 25000)).toBe(25);
    p = tickPlan(p, 5, 5, 50000);
    expect([p.stage, p.set]).toEqual(["countdown", 2]);
    p = tickPlan(p, 5, 5, 53000);
    expect(repsThisSet(p, 7, 5)).toBe(2);
    p = tickPlan(p, 10, 5, 70000);
    expect([p.stage, p.ended]).toEqual(["done", 70000]);
  });
  it("does not finish before the target is known, and formats time", () => {
    const p = tickPlan(startPlan(1, 30, 0), 0, 0, 3000);
    expect(tickPlan(p, 0, 0, 4000).stage).toBe("work");
    expect(clock(75.9)).toBe("1:15");
  });
});

describe("how-to", () => {
  const ex = { id: "squat", name: "Squat (hip angle, side-on)", target_joints: [], landmarks: [], common_errors: [], start_angle_deg: 170, target_angle_deg: 75,
    phases: [{ name: "rest", description: "Stand tall" }, { name: "moving_out", description: "Sit back and down" }],
    difficulty_levels: { "1": { target_reps: 5, range_fraction: 0.6, min_rep_duration_s: 1.5 } }, illustrative_only: true } as Exercise;
  it("says where to stand, the steps, sets and reps", () => {
    render(<HowTo exercise={ex} level={1} sets={3} restS={30} />);
    expect(screen.getAllByText("Sit back and down").length).toBeGreaterThan(0);
    expect(screen.getByText(/3 sets of 5 repetitions, 30 seconds rest/)).toBeTruthy();
    expect(cameraTip(ex.name)).toContain("side-on");
  });
});
