// The tips of the first launch (or of every launch, with "Show tips: Always"): three short cards over the moving
// scenery, one control each: a picture of its button, the control and what it does. They follow each other by themselves; a control moves on one card at
// once and does nothing else, so no card is skipped and nothing happens by accident. The last card ends them, and
// Back puts them away and stays in the app. main.ts marks them seen only then: a run closed mid-cards shows them again.
import type { Button } from "./buttons.ts";
import { createTimer } from "./timer.ts";

/** A hint card: the button it is about (its picture, buttons.ts), the control in words, and what it does. */
export interface Card {
  readonly button: Button;
  readonly control: string;
  readonly effect: string;
}

export const CARDS: readonly Card[] = [
  { button: "turn", control: "Turn", effect: "to the next land" },
  { button: "start", control: "Press Start", effect: "blow the whistle" },
  { button: "ok", control: "Press OK", effect: "for rain or snow" },
];

/** How long each card stays when no control moves it on. */
export const CARD_MS = 2800;
/**
 * A wheel turn this soon after a card came up does not move it on: one turn of the wheel sends several steps, and the
 * rest of a turn that moved on one card must not skip the next.
 */
export const TURN_GUARD_MS = 600;

export interface Hints {
  /** The card showing, or null. */
  readonly card: Card | null;
  /** Shows the cards from the first. */
  start(): void;
  /** A control used while a card shows: the next card, or the end after the last. A turn too soon counts for nothing. */
  step(turn: boolean): void;
  /** Back: puts them away. */
  end(): void;
}

/** `changed`: another card (or none) should be drawn. `done`: the cards ended, by the last card or by Back. */
export function createHints(changed: () => void, done: () => void, now: () => number = Date.now): Hints {
  const timer = createTimer();
  let at = -1;
  let shownAt = 0;

  const end = (): void => {
    if (at < 0) return;
    at = -1;
    timer.cancel();
    done();
  };

  const next = (): void => {
    if (at + 1 < CARDS.length) {
      at += 1;
      shownAt = now();
      timer.start(CARD_MS, next);
    } else {
      end();
    }
    changed();
  };

  return {
    get card() {
      return at >= 0 ? CARDS[at] : null;
    },
    start() {
      at = -1;
      next();
    },
    step(turn) {
      if (at < 0) return;
      if (turn && now() - shownAt < TURN_GUARD_MS) return;
      next();
    },
    end() {
      if (at < 0) return;
      end();
      changed();
    },
  };
}
