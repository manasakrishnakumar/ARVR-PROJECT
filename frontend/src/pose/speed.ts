/** Measures the live pipeline in the browser: pose time per camera frame, round trip to the backend, and frames per second.
 *  Round trips are matched in order (one reply per sample). Figures from the synthetic demo are not camera measurements. */
export function stats(v: number[]) {
  if (v.length === 0) return null;
  const s = [...v].sort((a, b) => a - b), at = (q: number) => s[Math.min(s.length - 1, Math.floor(q * s.length))];
  const mean = s.reduce((a, b) => a + b, 0) / s.length;
  return { n: s.length, mean, median: at(0.5), sd: Math.sqrt(s.reduce((a, b) => a + (b - mean) ** 2, 0) / s.length), p95: at(0.95), p99: at(0.99) };
}

export class SpeedMeter {
  pose: number[] = []; trip: number[] = []; toFeedback: number[] = []; gaps: number[] = [];
  camera = false;
  private pending: { sent: number; frame: number }[] = [];
  private lastFrame: number | null = null;
  private frameStart = 0;
  frame(start: number, end: number, camera: boolean) {
    this.camera = camera; this.frameStart = start;
    if (this.pose.length < 5000) this.pose.push(end - start);
    if (this.lastFrame !== null && this.gaps.length < 5000) this.gaps.push(start - this.lastFrame);
    this.lastFrame = start;
  }
  sent(now: number) { if (this.pending.length < 100) this.pending.push({ sent: now, frame: this.frameStart }); }
  replied(now: number) {
    const p = this.pending.shift();
    if (!p || this.trip.length >= 5000) return;
    this.trip.push(now - p.sent); this.toFeedback.push(now - p.frame);
  }
  report() {
    const gap = stats(this.gaps);
    return { source: this.camera ? "webcam" : "synthetic demo (not a camera measurement)", framesPerSecond: gap ? 1000 / gap.mean : null,
             poseMs: stats(this.pose), backendRoundTripMs: stats(this.trip), frameToFeedbackMs: stats(this.toFeedback),
             note: "frameToFeedbackMs starts when the browser takes the frame; it does not include camera exposure or screen refresh." };
  }
  text() {
    const r = this.report(), f = (x: ReturnType<typeof stats>) => (x ? `${x.median.toFixed(0)} ms (95%: ${x.p95.toFixed(0)})` : "n/a");
    return `${r.source}: ${r.framesPerSecond?.toFixed(0) ?? "n/a"} frames/s · pose ${f(r.poseMs)} · frame to feedback ${f(r.frameToFeedbackMs)}`;
  }
  download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(this.report(), null, 2)], { type: "application/json" }));
    a.download = "arvr-speed.json"; a.click(); URL.revokeObjectURL(a.href);
  }
}
