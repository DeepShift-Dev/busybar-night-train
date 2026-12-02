// The things that play once over the scenery: another train, a shooting star, the whistle's steam, the tunnel, the
// land's sign, and the opening (taking your seat in the private car). Each is shown, plays to its end, and is taken away again.
import { FRAMES, type LandArt } from "./art.ts";
import { AFTER_END_MS, FRAME_MS } from "./journey.ts";
import { createTimer, type Timer } from "./timer.ts";
import type { Element } from "./screen.ts";
import { onceOf, type Once } from "./views.ts";

const ALL: readonly Once[] = ["star", "train", "steam", "tunnel", "sign", "board"];

export interface Events {
  /** Plays it; when it has played and been taken away, runs `then` (or just asks for the displays). */
  play(what: Once, then?: () => void): void;
  showing(what: Once): boolean;
  /** Takes these away at once. */
  drop(whats: readonly Once[]): void;
  elements(land: LandArt): Element[];
  /** Takes nothing away any more: the app is leaving. */
  stop(): void;
}

export function createEvents(changed: () => void): Events {
  const showing: Record<Once, boolean> = { star: false, train: false, steam: false, tunnel: false, sign: false, board: false };
  /** How often each was played: its element's id alternates with it, as one that played to its end plays no more. */
  const turns: Record<Once, number> = { star: 0, train: 0, steam: 0, tunnel: 0, sign: 0, board: 0 };
  const timers: Record<Once, Timer> = {
    star: createTimer(),
    train: createTimer(),
    steam: createTimer(),
    tunnel: createTimer(),
    sign: createTimer(),
    board: createTimer(),
  };

  return {
    play(what: Once, then?: () => void): void {
      turns[what] += 1;
      showing[what] = true;
      timers[what].start(FRAMES[what] * FRAME_MS + AFTER_END_MS, () => {
        showing[what] = false;
        if (then !== undefined) then();
        else changed();
      });
      changed();
    },
    showing: (what: Once) => showing[what],
    drop(whats: readonly Once[]): void {
      for (const what of whats) {
        timers[what].cancel();
        showing[what] = false;
      }
    },
    elements(land: LandArt): Element[] {
      return ALL.filter((what) => showing[what]).map((what) => onceOf(what, turns[what], land));
    },
    stop(): void {
      for (const what of ALL) timers[what].cancel();
    },
  };
}
