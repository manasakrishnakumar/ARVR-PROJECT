import { describe, expect, it } from "vitest";
import { SideWatch } from "./coach";

describe("SideWatch", () => {
  it("warns when the other arm moves and the chosen one stays still", () => {
    const w = new SideWatch("LEFT");
    let msg = "";
    for (let i = 0; i < 40; i++) msg = w.update(i * 66, 165 + (i % 2), 160 - 90 * Math.sin(i / 8) ** 2);
    expect(msg).toMatch(/moving your right side, but left is selected/);
  });
  it("stays quiet when the chosen side does the exercise", () => {
    const w = new SideWatch("LEFT");
    let msg = "x";
    for (let i = 0; i < 40; i++) msg = w.update(i * 66, 160 - 90 * Math.sin(i / 8) ** 2, 165);
    expect(msg).toBe("");
  });
});
