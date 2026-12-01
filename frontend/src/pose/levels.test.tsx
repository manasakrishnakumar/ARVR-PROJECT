import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";
import LiveFeedback from "../components/LiveFeedback";
import { guestUnlockedLevel, passes, recordSession } from "./levels";

describe("level locks", () => {
  beforeEach(() => localStorage.clear());
  it("opens level 2 only after two correct sessions at level 1, then level 3", () => {
    expect(guestUnlockedLevel("squat")).toBe(1);
    recordSession("squat", 1, "a", true);
    recordSession("squat", 1, "a", true); // the same session counts once
    recordSession("squat", 1, "b", false);
    expect(guestUnlockedLevel("squat")).toBe(1);
    recordSession("squat", 1, "c", true);
    expect(guestUnlockedLevel("squat")).toBe(2);
    recordSession("squat", 2, "d", true); recordSession("squat", 2, "e", true);
    expect(guestUnlockedLevel("squat")).toBe(3);
    expect(guestUnlockedLevel("lunge")).toBe(1);
  });
  it("takes a pass back when the pain check-in says no", () => {
    recordSession("squat", 1, "a", true);
    recordSession("squat", 1, "a", false);
    expect(passes("squat", 1)).toBe(0);
  });
});

describe("live feedback panel", () => {
  const live = { type: "state" as const, phase: "target", counted_reps: 1, angle: 60, progress: 0.9, coach_level: "good", coach_text: "Correct! Hold it." };
  const rep = (index: number, label: string, feedback: string) => ({ type: "rep" as const, index, counted: label === "acceptable", label, score: 1, explanation: "", feedback, features: {} });
  it("says correct or not, what to change, and tallies repetitions", () => {
    const reps = [rep(1, "acceptable", "Good repetition."), rep(2, "insufficient_range", "Bend a little further.")] as never;
    const { rerender, container } = render(<LiveFeedback live={live} posture="" running requiredFraction={0.6} reps={reps} />);
    expect(container.textContent).toContain("CORRECT");
    expect(container.textContent).toContain("Target reached");
    expect(screen.getByText(/Repetition 2: not correct. Bend a little further./)).toBeTruthy();
    expect(container.textContent).toContain("Correct: 1 · Needs work: 1");
    rerender(<LiveFeedback live={{ ...live, progress: 0.3, coach_level: "go", coach_text: "Keep going." }} posture="Keep your back upright." running requiredFraction={0.6} reps={[]} />);
    expect(container.textContent).toContain("FIX THIS");
    expect(screen.getByRole("status").textContent).toBe("Keep your back upright.");
    expect(container.textContent).toContain("50% of the way");
  });
});
