import { describe, expect, it } from "vitest";
import { jointAngle } from "./angles";
import { demoLandmarks } from "./demoLandmarks";
import { vrHud, VR_COLOURS } from "./vrHud";

describe("VR panel", () => {
  it("explains the controllers before a session and shows the verdict during one", () => {
    expect(vrHud(false, "Squat", null, "", 0, []).lines.join(" ")).toContain("Trigger: start");
    const live = { type: "state" as const, phase: "target", counted_reps: 2, angle: 60, progress: 1, coach_level: "good", coach_text: "Correct! Hold it." };
    const h = vrHud(true, "Squat", live, "", 5, [{ label: "acceptable", counted: true }]);
    expect(h.title).toBe("CORRECT"); expect(h.colour).toBe(VR_COLOURS.good); expect(h.lines[1]).toContain("Reps 2 / 5");
    expect(vrHud(true, "Squat", live, "Keep your back upright.", 5, []).title).toBe("FIX THIS");
  });
  it("puts the demonstration on the chosen side", () => {
    const angle = (side: "LEFT" | "RIGHT", a: number, b: number, c: number) => { const l = demoLandmarks("elbow_flexion", 1, side)!; return jointAngle(l[a], l[b], l[c])!; };
    expect(angle("LEFT", 11, 13, 15)).toBeCloseTo(50, -1);
    expect(angle("RIGHT", 12, 14, 16)).toBeCloseTo(50, -1);
    expect(demoLandmarks("unknown", 0, "LEFT")).toBeNull();
  });
});
