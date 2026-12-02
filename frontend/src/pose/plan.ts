/** The daily exercise plan and what has been done today. Kept in this browser only. */
export interface PlanItem { exercise: string; side: "LEFT" | "RIGHT"; level: number; sets: number }
export interface DayPlan { items: PlanItem[]; reminder: string } // reminder "HH:MM" or ""

const PLAN = "arvr.plan", DONE = "arvr.done", SHOWN = "arvr.reminded";

function read<T>(key: string, fallback: T): T {
  try { return (JSON.parse(localStorage.getItem(key) ?? "null") as T) ?? fallback; } catch { return fallback; }
}
function write(key: string, value: unknown): void {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* storage unavailable */ }
}

export const today = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
export const itemKey = (i: { exercise: string; side: string }) => `${i.exercise}:${i.side}`;

export const loadPlan = (): DayPlan => read<DayPlan>(PLAN, { items: [], reminder: "" });
export const savePlan = (p: DayPlan) => write(PLAN, p);

export function markDone(exercise: string, side: string, d = new Date()): void {
  const done = read<Record<string, string[]>>(DONE, {}), day = today(d), key = itemKey({ exercise, side });
  if (!(done[day] ?? []).includes(key)) write(DONE, { [day]: [...(done[day] ?? []), key] }); // only today is needed
}
export const doneToday = (d = new Date()): string[] => read<Record<string, string[]>>(DONE, {})[today(d)] ?? [];

/** True once per day, after the reminder time, while something in the plan is still to do. */
export function reminderDue(now = new Date()): boolean {
  const p = loadPlan();
  if (!p.reminder || p.items.length === 0 || read<string>(SHOWN, "") === today(now)) return false;
  const [h, m] = p.reminder.split(":").map(Number);
  if (now.getHours() * 60 + now.getMinutes() < h * 60 + m) return false;
  const done = doneToday(now);
  return p.items.some((i) => !done.includes(itemKey(i)));
}
export const markReminded = (now = new Date()) => write(SHOWN, today(now));
