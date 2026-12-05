import type { Landmark } from "./types";

/** 33 landmarks as 132 rounded numbers [x, y, z, visibility, ...], or null when the list is incomplete. */
export function flatten(lm: Landmark[] | null | undefined): number[] | null {
  if (!lm || lm.length !== 33) return null;
  return lm.flatMap((l) => [l.x, l.y, l.z, l.visibility].map((v) => Math.round(v * 10000) / 10000));
}
