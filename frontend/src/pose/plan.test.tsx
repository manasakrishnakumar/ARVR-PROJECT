import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { compareSides, rangeSeries } from "../components/RangeTracker";
import PlanPage from "../pages/PlanPage";
import { doneToday, markDone, markReminded, reminderDue, savePlan } from "./plan";
import type { ProgressPoint } from "../types/api";

vi.mock("../hooks/useExercises", () => ({ useExercises: () => ({ exercises: [{ id: "elbow_flexion", name: "Elbow flexion" }], loading: false, error: null }) }));
const at = (h: number) => new Date(2026, 11, 2, h, 0);
const point = (side: string, mean_rom_deg: number) => ({ exercise_id: "elbow_flexion", side, mean_rom_deg }) as unknown as ProgressPoint;

describe("exercise plan", () => {
  beforeEach(() => localStorage.clear());
  it("ticks exercises done today only", () => {
    markDone("squat", "LEFT", at(9)); markDone("squat", "LEFT", at(9));
    expect(doneToday(at(20))).toEqual(["squat:LEFT"]);
    expect(doneToday(new Date(2026, 11, 3, 9))).toEqual([]);
  });
  it("reminds once a day, after the time, while something is left", () => {
    savePlan({ reminder: "10:30", items: [{ exercise: "squat", side: "LEFT", level: 1, sets: 1 }] });
    expect(reminderDue(at(9))).toBe(false);
    expect(reminderDue(at(11))).toBe(true);
    markReminded(at(11)); expect(reminderDue(at(12))).toBe(false);
    localStorage.removeItem("arvr.reminded"); markDone("squat", "LEFT", at(11));
    expect(reminderDue(at(12))).toBe(false);
  });
  it("adds an exercise to the plan from the page", async () => {
    render(<MemoryRouter><PlanPage /></MemoryRouter>);
    await userEvent.click(screen.getByRole("button", { name: "Add to plan" }));
    expect(screen.getByText(/Today: 0 of 1 done/)).toBeTruthy();
    expect(screen.getByRole("link", { name: "Start" }).getAttribute("href")).toContain("sets=2");
  });
});

describe("range and sides", () => {
  it("compares the latest left and right range and builds the chart rows", () => {
    const pts = [point("left", 80), point("left", 100), point("right", 75)];
    const [row] = compareSides(pts);
    expect(row.left).toBe(100); expect(row.right).toBe(75); expect(row.differencePct).toBeCloseTo(25, 5);
    expect(rangeSeries(pts, "elbow_flexion")).toEqual([{ n: 1, left: 80, right: 75 }, { n: 2, left: 100, right: null }]);
    expect(compareSides([point("left", 90)])[0].differencePct).toBeNull();
  });
});
