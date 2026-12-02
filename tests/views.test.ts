// The elements that are worked out rather than drawn: brightness, the clock, the back display (src/views.ts).
// Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { BUTTON_BLUE, controlParts, smallAdvance } from "../src/buttons.ts";
import { CARDS } from "../src/hints.ts";
import { HINT_X, backOf, clockOf, dimmerOf, helpLines, hintFront, onceOf } from "../src/views.ts";
import { chosenText, weatherText } from "../src/words.ts";

test("full brightness needs no dimmer", () => {
  assert.equal(dimmerOf(100), null);
});

test("Dim and Night lay black over the picture, see-through by how much light is left", () => {
  const night = dimmerOf(28) as unknown as { fill_colors: string[]; width: number; height: number };
  assert.deepEqual(night.fill_colors, ["#000000B8"]);
  assert.equal(night.width, 72);
  assert.equal(night.height, 16);
  const dim = dimmerOf(55) as unknown as { fill_colors: string[] };
  assert.deepEqual(dim.fill_colors, ["#00000073"]);
});

test("the clock goes on the side it is told, a pixel from the edges, its color dimmed with the picture", () => {
  type Text = { x: number; y: number; align: string; text: string; color: string };
  const at = new Date(2026, 10, 26, 9, 5);
  const [shadowLeft, left] = clockOf(at, true, 100, "left") as unknown as Text[];
  assert.equal(left.align, "top_left");
  assert.equal(left.x, 1);
  // The small font's digits start 2 px below y: y = -1 is row 1.
  assert.equal(left.y, -1);
  assert.equal(left.text, "09:05");
  assert.equal(shadowLeft.x, left.x + 1);
  assert.equal(shadowLeft.y, left.y + 1);
  const [shadowRight, right] = clockOf(at, false, 50, "right") as unknown as Text[];
  assert.equal(right.align, "top_right");
  // A right-aligned text ends 2 px before its anchor: on the BUSY Bar the digits end on column 69 of 0..71, their
  // shadow on 70.
  assert.equal(right.x, 71);
  assert.equal(shadowRight.x, 72);
  assert.equal(right.color, "#4F5362FF");
  // The 24-hour setting picks the form: on the left 09:05, on the right the 12-hour 9:05.
  assert.equal(right.text, "9:05");
  assert.equal(shadowRight.text, "9:05");
});

const view = { land: "Pine Hills", now: new Date(2026, 10, 26, 22, 0), hour24: true, coming: "Open Plain in 5 min", weather: "LET IT RAIN", chosen: null, light: 100 };
type Text = { id: string; type?: string; text?: string; z_index?: number; fill_colors?: string[] };
const texts = (elements: unknown): (string | undefined)[] => (elements as Text[]).map((e) => e.text);

test("the back display's help line names every control in the shared format, Back included", () => {
  const all = texts(backOf(view));
  assert.ok(all.includes("START: WHISTLE   OK: LET IT RAIN"));
  assert.ok(all.includes("TURN: CHANGE LAND   BACK: LEAVE"));
  for (const word of ["Pine Hills", "22:00", "Open Plain in 5 min"]) assert.ok(all.includes(word), word);
});

test("the back display's time follows the 24-hour setting", () => {
  const time = (hour24: boolean): string | undefined => (backOf({ ...view, hour24 }) as unknown as Text[]).find((e) => e.id === "b_time")?.text;
  assert.equal(time(true), "22:00");
  assert.equal(time(false), "10:00p");
});

test("once OK has chosen, the back display says it holds until the app is left", () => {
  assert.ok(!(backOf(view) as unknown as Text[]).some((e) => e.id === "b_chosen"));
  const note = (backOf({ ...view, chosen: chosenText(true, true) }) as unknown as Text[]).find((e) => e.id === "b_chosen");
  assert.equal(note?.text, "Snow on until you leave");
});

/** The small font's advances, read from busy-lib's own font map; text width is the sum less the last blank column. */
function smallWidths(): Map<string, number> {
  const url = new URL("../node_modules/@busy-app/busy-lib/dist/Utils/font/maps/small.json", import.meta.url);
  const font = JSON.parse(readFileSync(url, "utf8")).fonts.small as { runs: number[]; firstCode: number; fallback: number[] };
  const table = new Map<string, number>();
  let prev = font.firstCode;
  for (let i = 0; i < font.runs.length; i += 5) {
    const first = prev + font.runs[i];
    const last = first + font.runs[i + 1];
    for (let c = Math.max(first, 32); c <= Math.min(last, 126); c += 1) table.set(String.fromCharCode(c), font.runs[i + 2]);
    prev = last;
  }
  return table;
}
const SMALL = smallWidths();
const width = (text: string): number => [...text].reduce((sum, letter) => sum + (SMALL.get(letter) ?? 3), 0) - 1;

test("every help line, note and tip fits its display", () => {
  // The back display has 140 px between its margins, left of the BUSY Bar's status bar.
  for (const snow of [false, true]) {
    for (const falling of [false, true]) {
      for (const line of helpLines(weatherText(snow, falling))) assert.ok(width(line) <= 140, `${line}: ${width(line)}`);
      for (const on of [false, true]) assert.ok(width(chosenText(snow, on) ?? "") <= 140);
    }
  }
  // The front display is 72 px wide; a tip's words start at x 15, beside its button picture, and keep a pixel at the
  // right: 56 px, x 15 to x 70.
  assert.equal(HINT_X, 15);
  for (const { control, effect } of CARDS) {
    assert.ok(width(control) <= 56, `"${control}" is ${width(control)} px`);
    assert.ok(width(effect) <= 56, `"${effect}" is ${width(effect)} px`);
  }
});

test("a tip lies over the scenery: a see-through shade, and the words above it", () => {
  const [shade, corner, picture, top, bottom] = hintFront(CARDS[0], 100) as unknown as Text[];
  assert.equal(shade.fill_colors?.[0].slice(0, 7), "#000000");
  assert.ok((top.z_index ?? 0) > (shade.z_index ?? 0) && (bottom.z_index ?? 0) > (shade.z_index ?? 0));
  // The button's picture lies above the shade with the words, at the highest z.
  assert.equal(picture.type, "xpmbitmap");
  assert.equal(picture.z_index, top.z_index);
  // Behind the picture the corner is darker still, under the picture.
  assert.equal(corner.fill_colors?.[0].slice(0, 7), "#000000");
  assert.ok((corner.z_index ?? 0) < (picture.z_index ?? 0));
  // Over the clock and the dimmer (z 10 and 11) too.
  assert.ok((shade.z_index ?? 0) > 11);
});

test("every tip pictures the button it is about, inside the 12x16 corner left of the words", () => {
  assert.deepEqual(CARDS.map((card) => card.button), ["turn", "start", "ok"]);
  for (const card of CARDS) {
    const picture = hintFront(card, 100)[2] as unknown as { type: string; data: string; x: number; y: number };
    assert.equal(picture.type, "xpmbitmap");
    const [w, h] = picture.data.split("\n")[1].split(" ").map(Number);
    assert.ok(picture.x >= 1 && picture.x + w <= HINT_X - 2, `${card.button}: x ${picture.x}, ${w} wide`);
    assert.ok(picture.y >= 0 && picture.y + h <= 16, `${card.button}: y ${picture.y}, ${h} high`);
  }
  // The words name the button as the bar labels it.
  assert.match(CARDS[1].control, /Start/);
  assert.match(CARDS[2].control, /OK/);
});

test("the app's table of small-font advances is the bar's own", () => {
  for (let code = 32; code < 127; code += 1) {
    const letter = String.fromCharCode(code);
    assert.equal(smallAdvance(letter), SMALL.get(letter), `"${letter}"`);
  }
});

test("on every tip the control's name is button blue, the rest its line's own colour, the parts end to end", () => {
  type Part = { id: string; type: string; text: string; color: string; x: number; y: number; align: string };
  const named = { turn: "Turn", start: "Start", ok: "OK" } as const;
  for (const card of CARDS) {
    const texts = (hintFront(card, 100) as unknown as Part[]).filter((e) => e.type === "text");
    const top = texts.filter((e) => e.id.startsWith("h0"));
    const bottom = texts.filter((e) => e.id.startsWith("h1"));
    assert.equal(top.map((e) => e.text).join(""), card.control);
    assert.equal(bottom.map((e) => e.text).join(""), card.effect);
    const blue = texts.filter((e) => e.color === BUTTON_BLUE).map((e) => e.text);
    assert.deepEqual(blue, [named[card.button as keyof typeof named]], card.control);
    for (const e of top) if (e.color !== BUTTON_BLUE) assert.equal(e.color, "#FFFFFFFF");
    for (const e of bottom) assert.equal(e.color, "#FFD08CFF");
    for (const line of [top, bottom]) {
      let x = HINT_X;
      for (const e of line) {
        assert.equal(e.x, x, `"${e.text}" starts where the part before it ends`);
        assert.equal(e.y, line[0].y);
        assert.equal(e.align, line[0].align);
        x += smallAdvance(e.text);
      }
    }
  }
});

test("at Dim and Night a tip is dimmed with the picture: words, button blue and the button's picture", () => {
  type Part = { type: string; color?: string; data?: string };
  const colors = (light: number): string[] =>
    (hintFront(CARDS[0], light) as unknown as Part[]).flatMap((e) =>
      e.type === "text" ? [e.color ?? ""] : e.type === "xpmbitmap" ? (e.data ?? "").split("\n").filter((row) => / c #/.test(row)).map((row) => row.split(" c ")[1]) : [],
    );
  // The brightest channel of every color is at most `light` percent of full.
  const brightest = (color: string): number => Math.max(...[1, 3, 5].map((at) => parseInt(color.slice(at, at + 2), 16)));
  for (const light of [55, 28]) for (const color of colors(light)) assert.ok(brightest(color) <= Math.round(2.55 * light), `${color} at ${light}%`);
  const blue = (hintFront(CARDS[0], 28) as unknown as Part[]).find((e) => e.type === "text" && e.color?.startsWith("#1D"));
  assert.equal(blue?.color, "#1D3947FF", "button blue at 28 %");
});

test("the back display dims with the brightness setting, never below a readable floor", () => {
  const alpha = (light: number, id: string): number => parseInt(((backOf({ ...view, light }) as unknown as Text[]).find((e) => e.id === id) as { color?: string }).color?.slice(7, 9) ?? "", 16);
  assert.equal(alpha(100, "b_land"), 0xff);
  assert.equal(alpha(100, "b_next"), 0xa0);
  assert.ok(alpha(28, "b_land") < alpha(55, "b_land") && alpha(55, "b_land") < 0xff);
  for (const id of ["b_title", "b_time", "b_land", "b_next", "b_help1", "b_help2"]) assert.ok(alpha(28, id) >= 0x30, id);
});

test("control names are found whole, holds first, and never inside another word", () => {
  const blue = (text: string): string[] => controlParts(text).filter((p) => p.control).map((p) => p.text);
  assert.deepEqual(blue("Hold Start to edit"), ["Hold Start"]);
  assert.deepEqual(blue("Start: yes  Back: no"), ["Start", "Back"]);
  assert.deepEqual(blue("Press OK"), ["OK"]);
  assert.deepEqual(blue("Return to the BOOK"), []);
  assert.equal(controlParts("Start: yes  Back: no").map((p) => p.text).join(""), "Start: yes  Back: no");
});

test("the opening lies over the land, the tunnel and the sign, and under the dimmer and the clock", () => {
  type Z = { z_index: number; path?: string; loop?: boolean };
  const board = onceOf("board", 1) as unknown as Z;
  assert.equal(board.path, "animations/board.anim");
  assert.equal(board.loop, false);
  for (const under of ["sign", "tunnel", "steam"] as const) assert.ok((onceOf(under, 1) as unknown as Z).z_index < board.z_index);
  assert.ok((dimmerOf(28) as unknown as Z).z_index > board.z_index);
  for (const part of clockOf(new Date(2026, 11, 1, 21, 40), true, 100, "right") as unknown as Z[]) assert.ok(part.z_index > board.z_index);
});
