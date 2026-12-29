import { describe, expect, it } from "vitest";
import type { ProgressPoint } from "../types/api";
import { compare } from "./SinceLastTime";

const p = (session_id: string, extra: Partial<ProgressPoint> = {}): ProgressPoint => ({
  session_id, exercise_id: "knee_flexion", side: "left", started_at: "2026-12-01T10:00:00Z", is_demo: false, level: 1,
  counted_reps: 5, target_reps: 5, quality: 0.8, error_rate: 0.2, duration_s: 30, mean_rom_deg: 60, total_reps: 5, correct_reps: 3,
  classification: null, action: null, next_level: null, ...extra,
});

describe("compare with last time", () => {
  it("reports improvement against the previous session of the same exercise and side", () => {
    const c = compare([p("a"), p("x", { side: "right", mean_rom_deg: 90 }), p("b", { mean_rom_deg: 75, correct_reps: 5 })], "b")!;
    expect(c.previous?.session_id).toBe("a");
    expect(c.headline).toBe("You improved since last time.");
    expect(c.lines.map((l) => l.text)).toEqual(["Correct repetitions: 60% → 100%", "Movement range: 60° → 75°"]);
  });

  it("treats small changes as the same and more pain as lower", () => {
    expect(compare([p("a"), p("b", { mean_rom_deg: 62 })], "b")!.headline).toBe("About the same as last time.");
    expect(compare([p("a", { pain: 2 }), p("b", { pain: 6 })], "b")!.headline).toMatch(/lower than last time/);
  });

  it("does not claim a result when nothing was measured", () => {
    const none = { total_reps: 0, correct_reps: 0, mean_rom_deg: null };
    expect(compare([p("a"), p("b", none)], "b")!.headline).toMatch(/Not enough measured/);
  });

  it("says so for a first session and ignores unknown sessions", () => {
    expect(compare([p("a")], "a")!.headline).toMatch(/First saved session/);
    expect(compare([p("a")], "zzz")).toBeNull();
  });
});
