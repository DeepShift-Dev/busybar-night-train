// The app's one way to the displays. It keeps a single request in flight, sends only the elements that changed,
// and takes away the ones a new frame no longer has.
//
// A frame changes in one draw request: the new and changed elements, and every element the frame no longer has moved
// off the display under its own id (x OFF_X). The bar applies a request whole, so old and new never show together and
// the display is never empty between them. Those ids are cleared after, which shows nothing.
//
// A refusal is expected and never stops the app. Firmware 1.5.1 answers 409 to clears while a BUSY or custom timer
// runs, and to draws while a timer is active or paused. A refused clear: the new frame is drawn all the same, the old
// elements stay until the bar lets them go, and the whole display is cleared and drawn again as soon as it does. A
// refused draw: the newest frame is kept and sent again, whole, every few seconds until the bar takes it. Neither is
// reported as an error, and neither makes the land begin afresh.
import type { DisplayClearParams, DisplayDrawParams } from "@busy-app/busy-lib";
import { createTimer } from "./timer.ts";

export type Element = NonNullable<DisplayDrawParams["elements"]>[number];

/** The two calls the screen makes: shared/device.ts on the bar, a stand-in in the tests. */
export interface DisplayClient {
  DisplayDraw(params: DisplayDrawParams): Promise<unknown>;
  DisplayClear(params: DisplayClearParams): Promise<unknown>;
}

export interface Timing {
  /** After a failed draw, the first wait before trying again, and the longest. */
  readonly retryFirstMs: number;
  readonly retryMaxMs: number;
  /** While the bar refuses to clear, how often it is asked again. */
  readonly clearAgainMs: number;
}

const TIMING: Timing = { retryFirstMs: 500, retryMaxMs: 8000, clearAgainMs: 3000 };

/** Where an element that is going away is moved, in the same request as the new frame: off the display. */
export const OFF_X = -1000;

/** Above an idle app, below the BUSY Bar's own timer and notices. */
const PRIORITY = 50;

/** Whether the bar refused a request because something of higher priority (a BUSY or custom timer) holds the displays. */
export function refused(err: unknown): boolean {
  if (err === null || typeof err !== "object") return false;
  const { status, message } = err as { status?: unknown; message?: unknown };
  return status === 409 || (typeof message === "string" && /\b409\b|low priority/i.test(message));
}

export interface ScreenEvents {
  /** Something went wrong; said once when a run of failures begins, not on every try, and never for a refusal. */
  report(err: unknown): void;
  /** Draws began to fail: the displays are in an unknown state, and the whole frame is sent again after a pause. */
  lost(): void;
}

export interface Screen {
  /** Shows this frame. Frames asked for while one is being sent are skipped, except the newest. */
  show(frame: Element[]): void;
  /**
   * Forgets what is on the displays: the next frame clears them and is sent whole. Firmware 1.3.1 clears an app's
   * elements on a short Back, so a Back that stays in the app calls this; a request it overtook may fail unsaid.
   */
  reset(): void;
  /** Stops sending. */
  close(): void;
}

export function createScreen(app: string, client: DisplayClient, events: ScreenEvents, timing: Timing = TIMING): Screen {
  /** What the displays show, as far as the app knows: element id to the JSON last sent. */
  let shown = new Map<string, string>();
  /** The same elements as objects, to move off the display as they are when a frame no longer has them. */
  let shownElements = new Map<string, Element>();
  let wanted: Element[] | null = null;
  let last: Element[] | null = null;
  let busy = false;
  let closed = false;
  let clearFirst = false;
  /** True while elements the app no longer wants may still be on the displays, because the bar refused to clear. */
  let stale = false;
  /** True from a failed draw to the next one that goes through. */
  let failing = false;
  /** The wait before trying again after a failed draw, and its timer. */
  let pause = 0;
  /** Counts resets: a request sent before the latest one may fail, as what it acted on is gone. */
  let resets = 0;
  const retry = createTimer();
  const clearAgain = createTimer();

  /** Clears the app's elements; false when the bar refuses. */
  async function clearAll(): Promise<boolean> {
    try {
      await client.DisplayClear({ application_name: app });
      return true;
    } catch (err) {
      if (!stale && !refused(err)) events.report(err);
      return false;
    }
  }

  async function send(frame: Element[]): Promise<void> {
    const epoch = resets;
    if (clearFirst || (stale && !clearAgain.pending)) {
      if (await clearAll()) {
        stale = false;
        shown = new Map();
        shownElements = new Map();
      } else {
        stale = true;
        // After a failed draw the displays are unknown: draw everything again, over what is there.
        if (clearFirst) {
          shown = new Map();
          shownElements = new Map();
        }
      }
      clearFirst = false;
    }
    const next = new Map<string, string>();
    const nextElements = new Map<string, Element>();
    const changed: Element[] = [];
    for (const element of frame) {
      const json = JSON.stringify(element);
      next.set(element.id, json);
      nextElements.set(element.id, element);
      if (shown.get(element.id) !== json) changed.push(element);
    }
    const gone: string[] = [];
    const away: Element[] = [];
    shownElements.forEach((element, id) => {
      if (next.has(id)) return;
      gone.push(id);
      // The same element, type and all (another type under the same id is refused), only moved off the display.
      away.push({ ...element, x: OFF_X } as Element);
    });
    // One request: the new frame, and the old elements moved off the display, so the bar shows the new frame alone.
    const elements = changed.concat(away);
    if (elements.length > 0) await client.DisplayDraw({ application_name: app, priority: PRIORITY, elements });
    shown = next;
    shownElements = nextElements;
    if (gone.length > 0) {
      try {
        await client.DisplayClear({ application_name: app, element_ids: gone });
      } catch (err) {
        // Overtaken by a reset: those elements are gone already, and the next frame starts clean.
        if (epoch === resets) {
          if (!stale && !refused(err)) events.report(err);
          stale = true;
        }
      }
    }
    // Ask again later, with the newest frame, so leftovers go once the bar allows it even if nothing else changes.
    if (stale && !clearAgain.pending) {
      clearAgain.start(timing.clearAgainMs, () => {
        if (closed) return;
        if (wanted === null) wanted = last;
        void pump();
      });
    }
  }

  async function pump(): Promise<void> {
    if (busy || retry.pending) return;
    busy = true;
    while (wanted !== null && !closed) {
      const frame = wanted;
      wanted = null;
      last = frame;
      const epoch = resets;
      try {
        await send(frame);
        pause = 0;
        failing = false;
      } catch (err) {
        clearFirst = true;
        if (epoch !== resets) {
          // A reset overtook it: nothing is wrong, and the newest frame goes at once, whole.
          if (wanted === null) wanted = frame;
          continue;
        }
        if (wanted === null) wanted = frame;
        if (refused(err)) {
          // A timer holds the displays: nothing was drawn, and nothing is wrong. The newest frame goes again, whole,
          // at a steady pace until the bar takes it.
          retry.start(timing.clearAgainMs, () => void pump());
          break;
        }
        // Start clean, after a pause that grows while it keeps failing.
        if (!failing) {
          events.report(err);
          events.lost();
        }
        failing = true;
        pause = Math.min(timing.retryMaxMs, pause === 0 ? timing.retryFirstMs : pause * 2);
        retry.start(pause, () => void pump());
        break;
      }
    }
    busy = false;
  }

  return {
    show(frame: Element[]): void {
      wanted = frame;
      void pump();
    },
    reset(): void {
      resets += 1;
      clearFirst = true;
    },
    close(): void {
      closed = true;
      retry.cancel();
      clearAgain.cancel();
    },
  };
}
