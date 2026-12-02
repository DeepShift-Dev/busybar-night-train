// What goes on the displays: the layers of a land, the things that happen over them, the hint cards of the first
// launch, and the back display. Every picture is an animation the BUSY Bar plays by itself; the app names files.
import type { LandArt } from "./art.ts";
import { buttonPicture, controlLine } from "./buttons.ts";
import { dimmed, hex } from "./color.ts";
import type { Card } from "./hints.ts";
import type { LayerName, Track } from "./journey.ts";
import type { Element } from "./screen.ts";
import type { Weather } from "./weather.ts";
import { timeText } from "./words.ts";

/** The front display, in pixels. */
const FRONT = { width: 72, height: 16 } as const;

/**
 * What lies over what on the front display. Rain lies under the tunnel (no rain in a tunnel, and rain turns to snow
 * behind its wall); steam lies over it, so the whistle shows there too. The opening, taking your seat in your private
 * car, lies over everything but the dimmer: the land shows only through your window.
 */
const Z = { sky: 0, star: 1, far: 2, mid: 3, near: 4, train: 5, weather: 6, tunnel: 7, steam: 8, sign: 9, board: 10, dimmer: 11, clock: 12, shade: 14, hint: 15 } as const;

/** The things that are played once, over the scenery; "board" is the opening. */
export type Once = "star" | "train" | "steam" | "tunnel" | "sign" | "board";

function animation(id: string, file: string, z: number, loop: boolean, section = "default", awaited = false): Element {
  const element: Element = {
    id,
    type: "animation",
    path: `animations/${file}.anim`,
    loop,
    section,
    x: 0,
    y: 0,
    align: "top_left",
    z_index: z,
  };
  // Only where it is wanted: the firmware plays a file it has not shown yet from its first frame when asked to wait.
  return awaited ? { ...element, await_previous_end: true } : element;
}

/**
 * The sky of a land: its stars and moon, and what else does not move with the train. A land with a moon has a sky
 * for each of its phases (moon.ts says which is tonight's).
 */
export function skyOf(land: LandArt, phase: number): Element {
  return animation("sky", land.moon ? `${land.id}_sky_m${phase}` : `${land.id}_sky`, Z.sky, true);
}

/**
 * A layer of scenery, playing the stretch its track names. `generation` counts how often a land began: a new
 * beginning gets new elements, so the BUSY Bar starts the layer afresh even when the stretch is the same one.
 */
export function layerOf(land: LandArt, layer: LayerName, track: Track, generation: number): Element {
  return animation(`${layer}${generation % 2}`, `${land.id}_${layer}`, Z[layer], true, `s${track.stretch}`, track.awaited);
}

/** Rain on the window, or snow: beginning, falling or ending. */
export function weatherOf(weather: Weather): Element {
  // Only a stop section plays once; a weather that is waiting to stop still loops until its stop section is named.
  const ending = weather.section.startsWith("stop");
  return animation(`weather${weather.turn % 2}`, weather.kind, Z.weather, !ending, weather.section, weather.awaited);
}

/**
 * Something that is played once. `turn` counts how often it was played: the element's id alternates with it,
 * because an animation that has played to its end is not played again under the same id.
 */
export function onceOf(what: Once, turn: number, land?: LandArt): Element {
  const file = what === "sign" && land !== undefined ? `${land.id}_sign` : what;
  return animation(`${what}${turn % 2}`, file, Z[what], false);
}

/**
 * Brightness: black, partly see-through, over the whole front display. Not the animations' own opacity, which
 * makes each layer see-through, so the hills and sky show through the trees instead of the picture darkening.
 * Null at full brightness.
 */
export function dimmerOf(light: number): Element | null {
  if (light >= 100) return null;
  return {
    id: "dimmer",
    type: "rectangle",
    x: 0,
    y: 0,
    width: FRONT.width,
    height: FRONT.height,
    fill: "solid",
    fill_colors: [`#000000${hex(((100 - light) / 100) * 255)}`],
    border_width: 0,
    align: "top_left",
    z_index: Z.dimmer,
  };
}

/**
 * Darkness while the settings are read, a moment at launch: one black pixel, because a display with nothing on it
 * shows the BUSY Bar's own bright "Loading..." screen, too bright for a dark room when the setting says Night.
 */
export function waitingFront(): Element[] {
  return [{ id: "waiting", type: "rectangle", x: 0, y: 0, width: 1, height: 1, fill: "solid", fill_colors: ["#000000FF"], border_width: 0, align: "top_left" }];
}

/** The clock's soft starlight color, and its shadow's, the color of the night sky. */
const CLOCK_COLOR = "#9EA6C4";
const CLOCK_SHADOW = "#03050FFF";
/** The small font's digits start 2 px below their y: y = -1 puts them on rows 1 to 5, a pixel from the top edge. */
const CLOCK_Y = -1;
/**
 * Where the clock's text is anchored, left or right. A right-aligned text ends 2 px before its anchor (the font's
 * blank columns), so anchoring on column 71 puts the digits' last column on 69 and their shadow's on 70: a pixel
 * from the edge, as on the left.
 */
const CLOCK_X = { left: 1, right: FRONT.width - 1 } as const;

/**
 * The time in a top corner of the front display, on the side without the moon: soft starlight-colored digits
 * written straight on the sky, with a shadow one pixel down and to the right in the color of the night sky, so they
 * read over stars and mountain tops without a box around them. Digits and shadow keep a pixel from every edge.
 */
export function clockOf(now: Date, hour24: boolean, light: number, side: "left" | "right"): Element[] {
  const x = CLOCK_X[side];
  const align = side === "left" ? "top_left" : "top_right";
  const text = timeText(now, hour24);
  return [
    { id: "clock_shadow", type: "text", text, font: "small", color: CLOCK_SHADOW, x: x + 1, y: CLOCK_Y + 1, align, z_index: Z.clock },
    { id: "clock", type: "text", text, font: "small", color: dimmed(CLOCK_COLOR, light), x, y: CLOCK_Y, align, z_index: Z.clock + 1 },
  ];
}

// ---------------------------------------------------------------- the hints of the first launch

/** Where a tip's words start: right of the 12x16 corner that holds the picture of its button. */
export const HINT_X = 15;
const HINT_WHITE = "#FFFFFF";
const HINT_AMBER = "#FFD08C";

/**
 * A hint card (hints.ts) over the moving scenery: the picture of its button in the corner on the left, the control on
 * the top line beside it (its name in button blue), what it does below, all over a see-through shade that dims the
 * land enough for them to read while it still moves underneath. Words and picture lie above the dimmer, so they are
 * dimmed by their own colors, at `light` percent like the clock: at Night a tip is no brighter than the land.
 */
export function hintFront({ button, control, effect }: Card, light: number): Element[] {
  return [
    {
      id: "h_shade",
      type: "rectangle",
      x: 0,
      y: 0,
      width: FRONT.width,
      height: FRONT.height,
      fill: "solid",
      fill_colors: ["#00000060"],
      border_width: 0,
      align: "top_left",
      z_index: Z.shade,
    },
    // A darker corner behind the picture, so that no moon or lamp underneath joins onto the button's shape.
    {
      id: "h_corner",
      type: "rectangle",
      x: 0,
      y: 0,
      width: HINT_X - 1,
      height: FRONT.height,
      fill: "solid",
      fill_colors: ["#000000E0"],
      border_width: 0,
      align: "top_left",
      z_index: Z.shade,
    },
    buttonPicture(button, Z.hint, light),
    // The control's name in button blue, the rest of its line in white; what it does in soft amber.
    ...controlLine("h0", control, HINT_WHITE, HINT_X, -1, "top_left", Z.hint, light),
    ...controlLine("h1", effect, HINT_AMBER, HINT_X, FRONT.height + 1, "bottom_left", Z.hint, light),
  ];
}

// ---------------------------------------------------------------- the back display

/** The back display is 160x80 in gray; its right 12 px are the BUSY Bar's own status bar. */
type BackFont = "small" | "bold";

/** The back display's gray levels at full brightness, as the alpha of white: words, softer words, the title, the rule. */
const LEVEL = { white: 0xff, soft: 0xa0, dim: 0x60, rule: 0x40 } as const;
/** At Night the grays come down to about half; never below this floor, so the words stay readable in the dark. */
const BACK_NIGHT = 0.35;
const BACK_FLOOR = 0x30;

/** A gray of the back display at the brightness setting: the owner's side of the bar dims with the front. */
function gray(level: number, light: number): string {
  return `#FFFFFF${hex(Math.max(BACK_FLOOR, level * (BACK_NIGHT + ((1 - BACK_NIGHT) * light) / 100)))}`;
}
/** The back display's layout: a margin, where the time starts, and the rows from the top. */
const MARGIN = 4;
const TIME_X = 118;
const ROW = { title: 2, time: 2, land: 12, coming: 27, chosen: 36, rule: 48, help1: 52, help2: 62 } as const;

function back(id: string, text: string, font: BackFont, color: string, x: number, y: number): Element {
  return { id, type: "text", display: "back", text, font, color, x, y, align: "top_left" };
}

export interface BackView {
  readonly land: string;
  readonly now: Date;
  /** The time in 24-hour form, as the clock setting says. */
  readonly hour24: boolean;
  /** What comes next: "Open Plain in 4 min", "Through a tunnel to Old Town", "Staying in this land". */
  readonly coming: string;
  /** What OK does now: "LET IT SNOW", "STOP THE RAIN". */
  readonly weather: string;
  /** Once OK has chosen: "Snow on until you leave"; else null. */
  readonly chosen: string | null;
  /** The brightness setting, in percent. */
  readonly light: number;
}

/**
 * The help line, in the format every app shares: Start/Pause, OK and the wheel on the first line, Back on the second.
 * The longest first line, with "STOP THE SNOW", is 135 px of the 140 (tests/views.test.ts measures them).
 */
export function helpLines(weather: string): readonly [string, string] {
  return [`START: WHISTLE   OK: ${weather}`, "TURN: CHANGE LAND   BACK: LEAVE"];
}

/** The place and the hour, what comes next, what OK chose, and which control does what. */
export function backOf(view: BackView): Element[] {
  const [help1, help2] = helpLines(view.weather);
  const white = gray(LEVEL.white, view.light);
  const soft = gray(LEVEL.soft, view.light);
  const chosen = view.chosen === null ? [] : [back("b_chosen", view.chosen, "small", soft, MARGIN, ROW.chosen)];
  return [
    back("b_title", "NIGHT TRAIN", "small", gray(LEVEL.dim, view.light), MARGIN, ROW.title),
    back("b_time", timeText(view.now, view.hour24), "small", soft, TIME_X, ROW.time),
    back("b_land", view.land, "bold", white, MARGIN, ROW.land),
    back("b_next", view.coming, "small", soft, MARGIN, ROW.coming),
    ...chosen,
    {
      id: "b_rule",
      type: "rectangle",
      display: "back",
      x: MARGIN,
      y: ROW.rule,
      width: 140,
      height: 1,
      fill: "solid",
      fill_colors: [gray(LEVEL.rule, view.light)],
      border_width: 0,
      align: "top_left",
    },
    back("b_help1", help1, "small", white, MARGIN, ROW.help1),
    back("b_help2", help2, "small", white, MARGIN, ROW.help2),
  ];
}
