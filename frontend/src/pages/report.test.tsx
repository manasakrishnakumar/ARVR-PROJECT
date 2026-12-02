import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { expect, it, vi } from "vitest";
import ProgressReport from "./ProgressReport";

const user = { id: 1, username: "sample_person", preferences: {} };
vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ user, loading: false }) }));
vi.mock("../hooks/useExercises", () => ({ useExercises: () => ({ exercises: [{ id: "squat", name: "Squat" }], loading: false, error: null }) }));
vi.mock("../services/api", () => ({ api: { progress: () => Promise.resolve({ points: [ // made-up sample rows, only to test the layout
  { session_id: "a", exercise_id: "squat", side: "left", started_at: "2026-12-01T10:00:00Z", level: 1, counted_reps: 5, target_reps: 5, quality: 0.9, mean_rom_deg: 80, pain: 1, correct_reps: 5, total_reps: 5 },
  { session_id: "b", exercise_id: "squat", side: "right", started_at: "2026-12-02T10:00:00Z", level: 1, counted_reps: 4, target_reps: 5, quality: 0.8, mean_rom_deg: 60, pain: 2, correct_reps: 3, total_reps: 5 },
] }) } }));

it("shows the summary, range comparison, sessions and a print button", async () => {
  const { container } = render(<MemoryRouter><ProgressReport /></MemoryRouter>);
  expect(await screen.findByText("Summary by exercise")).toBeTruthy();
  expect(screen.getByRole("button", { name: /Save as PDF/ })).toBeTruthy();
  expect(screen.getByText("25% (left moves further)")).toBeTruthy();
  expect(container.textContent).toContain("Not a medical record");
  expect(container.querySelectorAll("table").length).toBe(3);
});
