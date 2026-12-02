import { describe, expect, it } from "vitest";
import { summarise } from "../pages/ProgressReport";
import { points, starText, stars } from "./score";
import type { ProgressPoint } from "../types/api";

const rep = (label: string, counted = true) => ({ label, counted });

describe("game score", () => {
  it("gives points for repetitions with a bonus for correct ones in a row", () => {
    expect(points([])).toBe(0);
    expect(points([rep("acceptable"), rep("acceptable"), rep("too_fast"), rep("acceptable"), rep("insufficient_range", false)])).toBe(10 + 12 + 5 + 10);
  });
  it("gives stars from the share done correctly", () => {
    expect([stars(0, 5), stars(1, 5), stars(3, 5), stars(5, 5), stars(0, 0)]).toEqual([0, 1, 2, 3, 0]);
    expect(starText(2)).toBe("★★☆");
  });
});

describe("progress report summary", () => {
  it("makes one line per exercise with first and latest range", () => {
    const p = (exercise_id: string, mean_rom_deg: number, pain: number | null) =>
      ({ session_id: String(mean_rom_deg), exercise_id, started_at: "2026-12-01T10:00:00Z", is_demo: false, level: 1, counted_reps: 5, target_reps: 5,
         quality: 0.9, mean_rom_deg, pain, correct_reps: 5, total_reps: 5 }) as unknown as ProgressPoint;
    const rows = summarise([p("squat", 60, null), p("squat", 75, 2), p("lunge", 40, null)]);
    expect(rows).toHaveLength(2);
    expect(rows[0]).toMatchObject({ exercise: "squat", sessions: 2, reps: 10, romFirst: 60, romLatest: 75, painLatest: 2, stars: 3 });
    expect(rows[1].painLatest).toBeNull();
  });
});
