import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import CoachBanner from "../components/CoachBanner";
import { postureCue, torsoLean, withSide } from "./coach";
import { standingPose } from "./trainer";
import type { Exercise } from "../types/api";

const ex = { id: "elbow_flexion", name: "Elbow", target_joints: ["elbow"], landmarks: ["LEFT_SHOULDER", "LEFT_ELBOW", "LEFT_WRIST"], common_errors: [],
  start_angle_deg: 160, target_angle_deg: 50, difficulty_levels: {}, illustrative_only: true, upright_torso_max_deg: 20 } as Exercise;
const leaning = () => { const lm = standingPose(); for (const i of [11, 12]) lm[i] = { ...lm[i], x: lm[i].x + 0.2 }; return lm; };

describe("side and posture", () => {
  it("moves every landmark to the chosen side", () => {
    expect(withSide(ex, "RIGHT").landmarks).toEqual(["RIGHT_SHOULDER", "RIGHT_ELBOW", "RIGHT_WRIST"]);
    expect(withSide(withSide(ex, "RIGHT"), "LEFT").landmarks).toEqual(ex.landmarks);
  });
  it("measures trunk lean and warns only past the limit", () => {
    expect(torsoLean(standingPose())).toBeCloseTo(0, 1);
    expect(torsoLean(leaning())!).toBeGreaterThan(30);
    expect(postureCue(ex, standingPose())).toBe("");
    expect(postureCue(ex, leaning())).toContain("back upright");
    expect(postureCue({ ...ex, upright_torso_max_deg: null }, leaning())).toBe("");
    expect(torsoLean(null)).toBeNull();
  });
});

describe("CoachBanner", () => {
  const live = { type: "state" as const, phase: "target", counted_reps: 1, angle: 50, progress: 1, coach_level: "good", coach_text: "Correct! Hold it." };
  it("shows the live cue, and a posture warning takes priority", () => {
    const { rerender } = render(<CoachBanner live={live} posture="" running />);
    expect(screen.getByRole("status").className).toContain("coach-good");
    rerender(<CoachBanner live={live} posture="Keep your back upright." running />);
    expect(screen.getByRole("status").textContent).toBe("Keep your back upright.");
    expect(screen.getByRole("status").className).toContain("coach-warn");
  });
});
