// Rain and snow over the scenery, as the app runs them: begun and ended gently, or at once behind the tunnel's wall,
// and the timers that carry a start on into the loop and take the weather away once it has ended. The rules for
// which section plays are in weather.ts.
import { AFTER_END_MS, FRAME_MS } from "./journey.ts";
import { createTimer } from "./timer.ts";
import type { Element } from "./screen.ts";
import { weatherOf } from "./views.ts";
import { NO_WEATHER, begin, carryOn, carryOnAfter, end, endsAfter, falling, type Kind, type Weather } from "./weather.ts";

export interface WeatherControl {
  /** Rain or snow is falling, or beginning to. */
  falling(): boolean;
  /** Begins: gently, from its start, or at once in full. */
  start(kind: Kind, gently: boolean): void;
  /** Ends: gently, drop by drop, or at once. */
  finish(gently: boolean): void;
  /**
   * Settles the weather in a land the train has just come to, behind the tunnel's wall: on or off, and rain that
   * falls on into a land where it snows turns to snow there, and back again.
   */
  settle(kind: Kind, want: boolean): void;
  /** The land begins afresh: the weather goes on as it was, in full, or not at all. */
  restart(kind: Kind): void;
  element(): Element | null;
  /** Cancels its timers: the app is leaving. */
  stop(): void;
}

export function createWeatherControl(changed: () => void): WeatherControl {
  let weather: Weather = NO_WEATHER;
  const timer = createTimer();

  const off = (): void => {
    weather = { ...weather, phase: "off" };
  };

  const control: WeatherControl = {
    falling: () => falling(weather),
    start(kind: Kind, gently: boolean): void {
      timer.cancel();
      weather = begin(weather, kind, Date.now(), gently);
      if (!gently) return;
      timer.start(carryOnAfter(kind), () => {
        weather = carryOn(weather);
        changed();
      });
    },
    finish(gently: boolean): void {
      timer.cancel();
      // Weather that is already ending and is asked to stop again goes at once: only a falling weather fades.
      if (!gently || !falling(weather)) {
        off();
        return;
      }
      const fade = (): void => {
        weather = end(weather, Date.now());
        timer.start(endsAfter(weather.kind) + AFTER_END_MS, () => {
          off();
          changed();
        });
      };
      const now = Date.now();
      if (now < weather.loopStart) {
        // Still beginning: the stop sections start from the full loop, so cutting over now would fill the window
        // at once. The start plays to its end, and the weather ends from there.
        weather = { ...carryOn(weather), phase: "stopping" };
        timer.start(weather.loopStart - now + FRAME_MS, () => {
          fade();
          changed();
        });
        return;
      }
      fade();
    },
    settle(kind: Kind, want: boolean): void {
      if (want && (!falling(weather) || weather.kind !== kind)) control.start(kind, false);
      else if (!want) control.finish(false);
    },
    restart(kind: Kind): void {
      if (falling(weather)) control.start(kind, false);
      else control.finish(false);
    },
    element: () => (weather.phase === "off" ? null : weatherOf(weather)),
    stop: () => timer.cancel(),
  };
  return control;
}
