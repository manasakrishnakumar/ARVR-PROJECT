import { useState } from "react";
import { Link } from "react-router-dom";
import { useExercises } from "../hooks/useExercises";
import { doneToday, itemKey, loadPlan, savePlan, type DayPlan, type PlanItem } from "../pose/plan";
import { guestUnlockedLevel } from "../pose/levels";

export default function PlanPage() {
  const { exercises } = useExercises();
  const [plan, setPlan] = useState<DayPlan>(loadPlan);
  const [draft, setDraft] = useState<PlanItem>({ exercise: "elbow_flexion", side: "LEFT", level: 1, sets: 2 });
  const done = doneToday();
  const change = (p: DayPlan) => { setPlan(p); savePlan(p); };
  const name = (id: string) => exercises.find((e) => e.id === id)?.name ?? id.replace(/_/g, " ");
  const finished = plan.items.filter((i) => done.includes(itemKey(i))).length;
  const add = () => change({ ...plan, items: [...plan.items.filter((i) => itemKey(i) !== itemKey(draft)), draft] });
  const askPermission = (time: string) => {
    change({ ...plan, reminder: time });
    if (time && "Notification" in window && Notification.permission === "default") void Notification.requestPermission();
  };

  return (
    <section className="card">
      <h1>My exercise plan</h1>
      <p className="muted">Your list for each day, saved in this browser. Illustrative only: follow the plan your physiotherapist gives you.</p>
      <div className="row">
        <label>Exercise{" "}<select value={draft.exercise} aria-label="Exercise" onChange={(e) => setDraft({ ...draft, exercise: e.target.value, level: 1 })}>
          {exercises.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
        <label>Side{" "}<select value={draft.side} aria-label="Side" onChange={(e) => setDraft({ ...draft, side: e.target.value as PlanItem["side"] })}><option value="LEFT">Left</option><option value="RIGHT">Right</option></select></label>
        <label>Level{" "}<select value={draft.level} aria-label="Level" onChange={(e) => setDraft({ ...draft, level: Number(e.target.value) })}>
          {[1, 2, 3].map((l) => <option key={l} value={l} disabled={l > guestUnlockedLevel(draft.exercise)}>{l}{l > guestUnlockedLevel(draft.exercise) ? " (locked)" : ""}</option>)}</select></label>
        <label>Sets{" "}<select value={draft.sets} aria-label="Sets" onChange={(e) => setDraft({ ...draft, sets: Number(e.target.value) })}>{[1, 2, 3].map((n) => <option key={n} value={n}>{n}</option>)}</select></label>
        <button type="button" className="primary" onClick={add}>Add to plan</button>
      </div>
      <div className="row">
        <label>Daily reminder{" "}<input type="time" value={plan.reminder} aria-label="Daily reminder" onChange={(e) => askPermission(e.target.value)} /></label>
        <span className="muted">Reminds you only while this app is open in the browser.</span>
      </div>
      <h2>Today: {finished} of {plan.items.length} done</h2>
      {plan.items.length === 0 && <p className="muted">Your plan is empty. Add an exercise above.</p>}
      <ul className="plan-list">
        {plan.items.map((i) => {
          const ok = done.includes(itemKey(i));
          return (
            <li key={itemKey(i)} className={ok ? "done" : ""}>
              <span><strong>{ok ? "✔ " : "○ "}{name(i.exercise)}</strong> · {i.side.toLowerCase()} side · level {i.level} · {i.sets} set{i.sets > 1 ? "s" : ""}</span>
              <span className="row">
                <Link className="btn primary" to={`/session?exercise=${i.exercise}&side=${i.side}&level=${i.level}&sets=${i.sets}`}>Start</Link>
                <button type="button" onClick={() => change({ ...plan, items: plan.items.filter((x) => itemKey(x) !== itemKey(i)) })} aria-label={`Remove ${name(i.exercise)}`}>Remove</button>
              </span>
            </li>
          );
        })}
      </ul>
      <p className="muted">An exercise is ticked after a camera session of it. Demo sessions do not count.</p>
    </section>
  );
}
