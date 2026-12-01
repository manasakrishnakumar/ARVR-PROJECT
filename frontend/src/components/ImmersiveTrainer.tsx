import { useEffect, useRef, useState } from "react";
import { demoFigure } from "../pose/demoFigure";
import { figureTo3D } from "../pose/figure3d";
import type { Exercise } from "../types/api";

type XrApi = { isSessionSupported?: (m: string) => Promise<boolean>; requestSession: (m: string, o?: object) => Promise<any> }; // eslint-disable-line @typescript-eslint/no-explicit-any

/** Immersive AR (WebXR): a life-size demonstration trainer standing in the real room, 2 metres ahead. Needs a device and browser with
 *  immersive AR (for example an ARCore Android phone with Chrome, over HTTPS). Body tracking is not available inside this mode. */
export default function ImmersiveTrainer({ exercise }: { exercise: Exercise | null }) {
  const [supported, setSupported] = useState<boolean | null>(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const overlay = useRef<HTMLDivElement>(null);
  const session = useRef<any>(null); // eslint-disable-line @typescript-eslint/no-explicit-any

  useEffect(() => {
    const xr = (navigator as unknown as { xr?: XrApi }).xr;
    if (!xr?.isSessionSupported) { setSupported(false); return; }
    xr.isSessionSupported("immersive-ar").then(setSupported).catch(() => setSupported(false));
  }, []);
  useEffect(() => () => { void session.current?.end(); }, []);

  const start = async () => {
    if (!exercise) return;
    setError("");
    try {
      const xr = (navigator as unknown as { xr: XrApi }).xr;
      const s = await xr.requestSession("immersive-ar", { requiredFeatures: ["local-floor"], optionalFeatures: ["dom-overlay"], domOverlay: { root: overlay.current } });
      const THREE = await import("three");
      const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
      renderer.xr.enabled = true;
      renderer.xr.setReferenceSpaceType("local-floor");
      const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera();
      scene.add(new THREE.HemisphereLight(0xffffff, 0x334455, 2.5));
      const sphere = new THREE.SphereGeometry(1, 16, 12), rod = new THREE.CylinderGeometry(1, 1, 1, 10);
      const moving = new THREE.MeshStandardMaterial({ color: 0xfbbf24 }), still = new THREE.MeshStandardMaterial({ color: 0x2dd4bf });
      const group = new THREE.Group();
      scene.add(group);
      const up = new THREE.Vector3(0, 1, 0), t0 = performance.now();
      renderer.setAnimationLoop(() => {
        const progress = (1 - Math.cos((2 * Math.PI * (performance.now() - t0)) / 5000)) / 2;
        const figure = demoFigure(exercise.id, progress);
        if (!figure) return;
        const { joints, bones } = figureTo3D(figure);
        group.clear();
        for (const j of joints) { const m = new THREE.Mesh(sphere, j.moving ? moving : still); m.position.set(...j.at); m.scale.setScalar(j.size); group.add(m); }
        for (const b of bones) {
          const a = new THREE.Vector3(...b.from), c = new THREE.Vector3(...b.to), d = c.clone().sub(a);
          const m = new THREE.Mesh(rod, b.moving ? moving : still);
          m.position.copy(a).add(c).multiplyScalar(0.5); m.scale.set(0.025, d.length(), 0.025); m.quaternion.setFromUnitVectors(up, d.normalize()); group.add(m);
        }
        renderer.render(scene, camera);
      });
      s.addEventListener("end", () => { renderer.setAnimationLoop(null); renderer.dispose(); session.current = null; setRunning(false); });
      await renderer.xr.setSession(s);
      session.current = s;
      setRunning(true);
    } catch (e) {
      setError(`Immersive AR could not start: ${(e as Error).message}`);
    }
  };

  return (
    <div className="howto">
      <h3>Immersive AR: trainer in your room</h3>
      <p className="muted">Places a life-size trainer 2 metres in front of you, in your real room, showing the chosen exercise. Walk around it and copy it.</p>
      <button type="button" className="primary" onClick={() => void start()} disabled={!supported || running || !exercise}>Place trainer in my room</button>
      {supported === false && <p className="notice">This device or browser has no immersive AR. Use an ARCore-capable Android phone with Chrome over HTTPS (see the user guide). Laptops do not support it.</p>}
      {error && <p className="error" role="alert">{error}</p>}
      <div ref={overlay} className={running ? "xr-overlay" : "hidden"}>
        <p>{exercise?.name}: copy the trainer. Stop if you feel pain.</p>
        <button type="button" className="end" onClick={() => void session.current?.end()}>End AR</button>
      </div>
    </div>
  );
}
