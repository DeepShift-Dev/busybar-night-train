// The journey from land to land: the land the window shows, the tunnel that leads to another, and the next tunnel
// that comes by itself. It owns the scenery, begins a land afresh when the picture can no longer be trusted (a failed
// draw, a clock that jumped), and says on the back display what comes next.
import { LANDS, TUNNEL_COVERS, type LandArt } from "./art.ts";
import type { Events } from "./events.ts";
import { FRAME_MS } from "./journey.ts";
import { createScenery } from "./scenery.ts";
import type { Element } from "./screen.ts";
import { createTimer } from "./timer.ts";
import { comingText } from "./words.ts";

const MINUTE_MS = 60000;

/** After a draw request failed: how long to wait before the land begins afresh, doubling up to the most. */
const RECOVER_MS = 2000;
const RECOVER_MOST_MS = 30000;
/** A failure this long after the last one starts the waiting from the beginning again. */
const RECOVER_FORGET_MS = 60000;

/**
 * Where a turn of the wheel takes the train from land `here` of `count`: one land on or back, whatever the size of the
 * turn, and nowhere while it is in a tunnel or for a turn of nothing: one land per tunnel, chosen in play-testing.
 */
export function tunnelTo(here: number, by: number, count: number, inTunnel: boolean): number | null {
  if (inTunnel || by === 0) return null;
  return (here + (by > 0 ? 1 : -1) + count) % count;
}

export interface Ride {
  /** The land the window shows. */
  readonly land: LandArt;
  /** The land the train is bound for: the one a tunnel leads to, otherwise the one it is in. */
  readonly bound: LandArt;
  /** When the next tunnel comes by itself, in ms since 1970; 0 when none is planned. */
  readonly leavesAt: number;
  /** The journey begins: the land from its beginning, its sign (unless the tips will show it later), the next tunnel planned. */
  begin(sign: boolean): void;
  /**
   * On to the next land, or back to the one before, by the way `by` points: into a tunnel and out of it there. One land
   * per tunnel: a turn while the train is in a tunnel does nothing.
   */
  travel(by: number): void;
  /** Plans the next tunnel a stay from now; none when the train stays. */
  planNext(): void;
  /** The land begins afresh as it was. */
  restart(): void;
  /** A draw failed: the land begins afresh after a pause, longer when failures keep coming. */
  recover(): void;
  /** The sky and the three layers of the land. */
  elements(): Element[];
  /** The back display's line about what comes next. */
  coming(now: number): string;
  stop(): void;
}

export interface RideOptions {
  readonly events: Events;
  /** The id of the land to begin in; an unknown one begins in the first. */
  readonly startIn: string | null;
  /** Minutes in a land before the next tunnel; 0 when the train stays. */
  readonly stay: () => number;
  /** The train has come to a land (`entering`), or the land begins afresh as it was: its weather follows. */
  readonly arrived: (entering: boolean) => void;
  readonly changed: () => void;
}

export function createRide(options: RideOptions): Ride {
  const { events, stay, arrived, changed } = options;
  let here = Math.max(0, LANDS.findIndex((land) => land.id === options.startIn));
  let bound = here;
  let leavesAt = 0;
  let recoverWait = RECOVER_MS;
  let lastFailure = 0;
  const swapTimer = createTimer();
  const nextTimer = createTimer();
  const recoverTimer = createTimer();
  // A clock that jumped leaves every stretch's time wrong: the land begins again.
  const scenery = createScenery({ changed, jumped: () => arrive(here, false) });

  function arrive(index: number, entering: boolean): void {
    here = index;
    scenery.begin(LANDS[here]);
    arrived(entering);
    changed();
  }

  const planNext = (): void => {
    nextTimer.cancel();
    leavesAt = 0;
    if (stay() <= 0) return;
    leavesAt = Date.now() + stay() * MINUTE_MS;
    nextTimer.start(stay() * MINUTE_MS, () => travel(1));
  };

  function travel(by: number): void {
    const to = tunnelTo(here, by, LANDS.length, events.showing("tunnel"));
    if (to === null) return;
    bound = to;
    // Nothing else crosses the mouth of a tunnel.
    events.drop(["train", "steam", "sign", "star"]);
    nextTimer.cancel();
    leavesAt = 0;
    // Behind the wall, halfway through the part that covers the whole display, the land changes.
    swapTimer.start(((TUNNEL_COVERS.from + TUNNEL_COVERS.to) / 2) * FRAME_MS, () => arrive(bound, true));
    events.play("tunnel", () => {
      planNext();
      events.play("sign");
    });
  }

  return {
    get land() {
      return LANDS[here];
    },
    get bound() {
      return LANDS[bound];
    },
    get leavesAt() {
      return leavesAt;
    },
    begin(sign) {
      arrive(here, true);
      planNext();
      if (sign) events.play("sign");
    },
    travel,
    planNext,
    restart: () => arrive(here, false),
    recover() {
      const now = Date.now();
      if (now - lastFailure > RECOVER_FORGET_MS) recoverWait = RECOVER_MS;
      lastFailure = now;
      recoverTimer.start(recoverWait, () => arrive(here, false));
      recoverWait = Math.min(recoverWait * 2, RECOVER_MOST_MS);
    },
    elements: () => scenery.elements(),
    coming(now) {
      return comingText({
        tunnel: events.showing("tunnel"),
        bound: LANDS[bound].name,
        next: LANDS[(here + 1) % LANDS.length].name,
        stay: stay(),
        leavesAt,
        now,
      });
    },
    stop() {
      swapTimer.cancel();
      nextTimer.cancel();
      recoverTimer.cancel();
      scenery.stop();
    },
  };
}
