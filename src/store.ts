// What the app remembers between launches: the land the train was in, and whether the hints were shown. The land
// is written at once when the train sets off for another or comes to one, then at most every 2 s (main.ts), and when
// the app is left; nothing while the train merely runs.
const LAND = "land";
const HINT = "hint";

/** The id of the land the train was last in; null the first time. */
export function savedLand(): string | null {
  try {
    return localStorage.getItem(LAND);
  } catch {
    return null;
  }
}

export function saveLand(id: string): void {
  if (savedLand() !== id) localStorage.setItem(LAND, id);
}

export function hintSeen(): boolean {
  try {
    return localStorage.getItem(HINT) === "1";
  } catch {
    return false;
  }
}

export function markHintSeen(): void {
  localStorage.setItem(HINT, "1");
}
