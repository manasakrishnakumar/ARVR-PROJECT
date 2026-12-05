import { describe, expect, it } from "vitest";
import { flatten } from "./flatten";
import { SpeedMeter, stats } from "./speed";

describe("speed meter", () => {
  it("computes the summary statistics", () => {
    const s = stats([10, 20, 30, 40])!;
    expect(s.mean).toBe(25); expect(s.median).toBe(30); expect(s.p99).toBe(40); expect(stats([])).toBeNull();
  });
  it("matches replies to samples in order and labels the demo", () => {
    const m = new SpeedMeter();
    m.frame(0, 8, false); m.sent(9); m.replied(12);
    m.frame(100, 110, false);
    const r = m.report();
    expect(r.backendRoundTripMs!.mean).toBe(3); expect(r.frameToFeedbackMs!.mean).toBe(12); expect(r.framesPerSecond).toBe(10);
    expect(r.source).toContain("not a camera measurement");
  });
  it("flattens only complete landmark lists", () => {
    expect(flatten([])).toBeNull();
    expect(flatten(Array.from({ length: 33 }, () => ({ x: 0.123456, y: 0, z: 0, visibility: 1 })))!.slice(0, 4)).toEqual([0.1235, 0, 0, 1]);
  });
});
