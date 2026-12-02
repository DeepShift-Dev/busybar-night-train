// The words on the back display. Pure functions, so they can be tested without a BUSY Bar (tests/words.test.ts).

const MINUTE_MS = 60000;

const two = (n: number): string => (n < 10 ? `0${n}` : String(n));

/**
 * The time as the back display and the front display's clock show it. On a 24-hour clock "07:05", "21:40"; on a
 * 12-hour clock, as Night Log writes it, before noon plain ("7:05") and from noon on with a "p" ("9:40p").
 */
export function timeText(now: Date, hour24: boolean): string {
  const h = now.getHours();
  const m = two(now.getMinutes());
  if (hour24) return `${two(h)}:${m}`;
  return `${h % 12 === 0 ? 12 : h % 12}:${m}${h < 12 ? "" : "p"}`;
}

export interface Coming {
  /** The train is in a tunnel, on its way to `bound`. */
  readonly tunnel: boolean;
  /** The land the tunnel leads to. */
  readonly bound: string;
  /** The land after this one. */
  readonly next: string;
  /** Minutes in a land before the next tunnel; 0 when the train stays. */
  readonly stay: number;
  /** When the next tunnel comes by itself, in ms since 1970; 0 when none is planned yet. */
  readonly leavesAt: number;
  readonly now: number;
}

/** What comes next: "Open Plain in 4 min", "Through a tunnel to Old Town", "Staying in this land". */
export function comingText(c: Coming): string {
  if (c.tunnel) return `Through a tunnel to ${c.bound}`;
  if (c.stay <= 0) return "Staying in this land";
  // Before the journey has begun (the hint cards), the first tunnel is a whole stay away.
  const minutes = c.leavesAt > 0 ? Math.ceil((c.leavesAt - c.now) / MINUTE_MS) : c.stay;
  return minutes < 1 ? `${c.next} is next` : `${c.next} in ${minutes} min`;
}

/** What OK does now, in the back display's help line. */
export function weatherText(snow: boolean, falling: boolean): string {
  if (snow) return falling ? "STOP THE SNOW" : "LET IT SNOW";
  return falling ? "STOP THE RAIN" : "LET IT RAIN";
}

/** The back display's note once OK has chosen, which holds over the setting until the app is left; else null. */
export function chosenText(snow: boolean, chosen: boolean | null): string | null {
  if (chosen === null) return null;
  return `${snow ? "Snow" : "Rain"} ${chosen ? "on" : "off"} until you leave`;
}
