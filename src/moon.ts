// Tonight's moon: which of the eight drawings of it (tools/art/draw.py, PHASES) the sky shows. Worked out from the
// bar's own clock, which counts in UTC, so the time zone does not matter.

/** The moon's drawings, from new (0) through the first quarter (2), full (4) and the last quarter (6). */
export const PHASES = 8;

/** Days from one new moon to the next, on average. */
const SYNODIC_DAYS = 29.530588853;
/** A new moon to count from: 6 January 2000, 18:14 UTC. */
const NEW_MOON_MS = Date.UTC(2000, 0, 6, 18, 14);
const DAY_MS = 86400000;

/** The drawing nearest the moon's phase at `now` (ms since 1970, UTC). */
export function moonPhase(now: number): number {
  const age = (now - NEW_MOON_MS) / DAY_MS / SYNODIC_DAYS;
  const part = age - Math.floor(age);
  return Math.floor(part * PHASES + 0.5) % PHASES;
}
