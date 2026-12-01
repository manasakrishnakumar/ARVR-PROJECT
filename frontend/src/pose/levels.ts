/** Level locks for guests (signed-in users' locks come from the server). Level n+1 opens after PASSES_NEEDED sessions done correctly at
 *  level n. Only real camera sessions count. Kept in this browser only. */
export const PASSES_NEEDED = 2;
const KEY = "arvr.passes";
type Store = Record<string, Record<string, string[]>>; // exercise -> level -> ids of passing sessions

function load(): Store {
  try { return JSON.parse(localStorage.getItem(KEY) ?? "{}") as Store; } catch { return {}; }
}

export function passes(exerciseId: string, level: number): number {
  return load()[exerciseId]?.[level]?.length ?? 0;
}

/** Record whether a session passed. Calling it again for the same session (after the pain check-in) replaces the earlier result. */
export function recordSession(exerciseId: string, level: number, sessionId: string, passed: boolean): void {
  const store = load();
  const levels = (store[exerciseId] ??= {});
  const ids = (levels[level] ?? []).filter((id) => id !== sessionId);
  levels[level] = passed ? [...ids, sessionId] : ids;
  try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { /* storage unavailable: locks stay as they were */ }
}

export function guestUnlockedLevel(exerciseId: string, highest = 3): number {
  let level = 1;
  while (level < highest && passes(exerciseId, level) >= PASSES_NEEDED) level++;
  return level;
}
