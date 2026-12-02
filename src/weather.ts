// Rain and snow on the window: what plays, and which section to cut to so it stops without a jump.
//
// The weather is one animation file with a loop, a start that runs into the loop without a seam, and a set of
// stop sections, one for every few frames of the loop (tools/make_art.py, class Weather). To start, the app names
// "start" and, halfway through it, "loop" with await_previous_end. To stop, it works out which frame of the loop
// the display is on and cuts at once to the stop section that begins there.
import { WEATHER } from "./art.ts";
import { FRAME_MS } from "./journey.ts";

export type Kind = keyof typeof WEATHER;
export type Phase = "off" | "starting" | "on" | "stopping";

export interface Weather {
  readonly phase: Phase;
  readonly kind: Kind;
  /** "start", "loop" or "stop<k>". */
  readonly section: string;
  readonly awaited: boolean;
  /** When the loop's first frame shows, or showed, in ms since 1970. */
  readonly loopStart: number;
  /** Goes up with every new element: its id alternates with it, as a section that played to its end takes no other. */
  readonly turn: number;
}

export const NO_WEATHER: Weather = { phase: "off", kind: "rain", section: "loop", awaited: false, loopStart: 0, turn: 0 };

/** Rain or snow is falling, or beginning to. */
export function falling(weather: Weather): boolean {
  return weather.phase === "starting" || weather.phase === "on";
}

/** The weather beginning now: gently, from its start section, or at once, in full (behind the tunnel's wall). */
export function begin(previous: Weather, kind: Kind, now: number, gently: boolean): Weather {
  return {
    phase: gently ? "starting" : "on",
    kind,
    section: gently ? "start" : "loop",
    awaited: false,
    loopStart: now + (gently ? WEATHER[kind].start * FRAME_MS : 0),
    turn: previous.turn + 1,
  };
}

/** The start section is half over: the loop is named to follow it. */
export function carryOn(weather: Weather): Weather {
  return { ...weather, phase: "on", section: "loop", awaited: true };
}

/** How long, in ms, before the loop must be named to follow the start. */
export function carryOnAfter(kind: Kind): number {
  return (WEATHER[kind].start * FRAME_MS) / 2;
}

/** The weather ending now, from the frame of the loop the display is on. */
export function end(weather: Weather, now: number): Weather {
  const art = WEATHER[weather.kind];
  // The display takes about a frame to cut over: the loop's frame then is the one to match.
  const frame = Math.floor((now + FRAME_MS - weather.loopStart) / FRAME_MS);
  const at = ((frame % art.loop) + art.loop) % art.loop;
  const stop = Math.round(at / art.every) % art.stops;
  return { ...weather, phase: "stopping", section: `stop${stop}`, awaited: false };
}

/** How long, in ms, the weather takes to end. */
export function endsAfter(kind: Kind): number {
  return WEATHER[kind].stop * FRAME_MS;
}
