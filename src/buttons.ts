// Pictures of the BUSY Bar's own buttons for the tips, drawn the way they look from above. The patterns are the
// contest project's shared ones (START_12, OK_11 and BACK_7 in its .tools/button_glyphs.py), copied from Routine's
// src/buttons.ts so that every app's tips look alike: Start/Pause is a wide plate whose front edge is the longest, OK is
// the round wheel, Back a small round button. Each is one xpmbitmap element in the 12x16 corner left of the words.
import { dimmed } from "./color.ts";
import type { Element } from "./screen.ts";

/** Which button a tip is about, and how: the wheel turned, pressed or held; Start/Pause pressed or held; Back. */
export type Button = "turn" | "start" | "holdStart" | "ok" | "hold" | "back";

const START = ["..########..", ".##########.", "############", "############", "############"];
const WHEEL = [
  "...#####...",
  "..#.....#..",
  ".#.......#.",
  "#...ooo...#",
  "#..ooooo..#",
  "#..ooooo..#",
  "#..ooooo..#",
  "#...ooo...#",
  ".#.......#.",
  "..#.....#..",
  "...#####...",
];
const BACK = ["..###..", ".#*###.", "#**####", "#*****#", "#**####", ".#*###.", "..###.."];

/** The button's grey, the white of the part that is used, and the amber of a hold. */
const BODY = "#B0B0B0";
const LIT = "#FFFFFF";
const HELD = "#FFB020";

/** Rows, letters' colours, and where the picture sits so that it is centred in the 12x16 corner left of the words. */
const PICTURES: Record<Button, { rows: string[]; colors: Record<string, string>; x: number; y: number }> = {
  // Turning: the ring is what moves, so it is the lit part.
  turn: { rows: WHEEL, colors: { "#": LIT, o: BODY }, x: 1, y: 2 },
  start: { rows: START, colors: { "#": BODY }, x: 1, y: 5 },
  holdStart: { rows: START, colors: { "#": HELD }, x: 1, y: 5 },
  // Pressing the wheel lights its centre; holding it lights it amber.
  ok: { rows: WHEEL, colors: { "#": BODY, o: LIT }, x: 1, y: 2 },
  hold: { rows: WHEEL, colors: { "#": BODY, o: HELD }, x: 1, y: 2 },
  back: { rows: BACK, colors: { "#": BODY, "*": LIT }, x: 3, y: 4 },
};

/**
 * The picture of a button, as an XPM2 bitmap with a clear background, at `z` over whatever lies beneath, its colors at
 * `light` percent like the words beside it.
 */
export function buttonPicture(button: Button, z: number, light = 100, id = "h_btn"): Element {
  const { rows, colors, x, y } = PICTURES[button];
  const letters = Object.keys(colors);
  const data = [
    "! XPM2",
    `${rows[0].length} ${rows.length} ${letters.length + 1} 1`,
    ". c none",
    ...letters.map((letter) => `${letter} c ${dimmed(colors[letter], light).slice(0, 7)}`),
    ...rows,
  ].join("\n");
  return { id, type: "xpmbitmap", data, x, y, align: "top_left", z_index: z };
}

// ---------------------------------------------------------------- the buttons' names in words

/** On the front display a control's name is drawn in this blue (blue is for information), the rest as it was. */
export const BUTTON_BLUE = "#66CCFFFF";

/** The controls' names as the bar labels them; a hold is named whole, so it comes first. */
const NAMES = ["Hold Start", "Hold OK", "Start", "OK", "Back", "Turn"];

/**
 * The small font's advance of every printable letter, space (2) to tilde, one digit each: measured from busy-lib's
 * font map (tests/views.test.ts checks it), far lighter than the map itself.
 */
const SMALL_ADVANCES = "22464552334423234344444444234444555555555245465555554546444333444444443442342644443434464444245";

/** How far a text in the small font moves the next one along. */
export function smallAdvance(text: string): number {
  let sum = 0;
  for (let i = 0; i < text.length; i += 1) {
    const at = text.charCodeAt(i) - 32;
    sum += at >= 0 && at < SMALL_ADVANCES.length ? SMALL_ADVANCES.charCodeAt(at) - 48 : 5;
  }
  return sum;
}

/** Where `name` first stands as a word of its own in `text` (not inside another word), or -1. */
function whole(text: string, name: string): number {
  const letter = (at: number): boolean => /[A-Za-z]/.test(text.charAt(at));
  for (let at = text.indexOf(name); at >= 0; at = text.indexOf(name, at + 1)) {
    if (!letter(at - 1) && !letter(at + name.length)) return at;
  }
  return -1;
}

/** A line's words in parts: whether each names a control, so it is drawn blue. */
export function controlParts(text: string): { readonly text: string; readonly control: boolean }[] {
  const parts: { text: string; control: boolean }[] = [];
  let rest = text;
  while (rest.length > 0) {
    let at = -1;
    let name = "";
    for (const candidate of NAMES) {
      const found = whole(rest, candidate);
      if (found >= 0 && (at < 0 || found < at)) {
        at = found;
        name = candidate;
      }
    }
    if (at < 0) {
      parts.push({ text: rest, control: false });
      break;
    }
    if (at > 0) parts.push({ text: rest.slice(0, at), control: false });
    parts.push({ text: name, control: true });
    rest = rest.slice(at + name.length);
  }
  return parts;
}

/**
 * A line of small text, left-aligned at x, with every control it names in BUTTON_BLUE and the rest in `color`, both at
 * `light` percent: one text element per part, each starting where the one before it ends. Ids are `id`, `id_1`, `id_2`.
 */
export function controlLine(id: string, text: string, color: string, x: number, y: number, align: "top_left" | "bottom_left", z: number, light = 100): Element[] {
  const out: Element[] = [];
  let at = x;
  controlParts(text).forEach((part, i) => {
    out.push({ id: i === 0 ? id : `${id}_${i}`, type: "text", text: part.text, font: "small", color: dimmed(part.control ? BUTTON_BLUE : color, light), x: at, y, align, z_index: z });
    at += smallAdvance(part.text);
  });
  return out;
}
