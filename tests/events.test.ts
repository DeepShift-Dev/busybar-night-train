// The things that play once over the scenery: shown, played to the end, taken away (src/events.ts).
// Run: npm test
import assert from "node:assert/strict";
import { afterEach, beforeEach, mock, test } from "node:test";
import { FRAMES, LANDS } from "../src/art.ts";
import { AFTER_END_MS, FRAME_MS } from "../src/journey.ts";
import { createEvents } from "../src/events.ts";

type Item = { id: string; path: string; loop: boolean };
const land = LANDS[0];
const lasts = (what: keyof typeof FRAMES) => FRAMES[what] * FRAME_MS + AFTER_END_MS;

beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 1_000_000 }));
afterEach(() => mock.timers.reset());

function make() {
  const calls = { changed: 0 };
  const events = createEvents(() => (calls.changed += 1));
  return { calls, events };
}

test("playing something shows it and asks for a redraw", () => {
  const { calls, events } = make();
  events.play("train");
  assert.equal(events.showing("train"), true);
  assert.equal(events.showing("star"), false);
  assert.equal(calls.changed, 1);
  const [item] = events.elements(land) as unknown as Item[];
  assert.equal(item.path, "animations/train.anim");
  assert.equal(item.loop, false);
  events.stop();
});

test("its element id alternates between two on successive plays", () => {
  const { events } = make();
  events.play("train");
  assert.equal((events.elements(land)[0] as unknown as Item).id, "train1");
  mock.timers.tick(lasts("train"));
  events.play("train");
  assert.equal((events.elements(land)[0] as unknown as Item).id, "train0");
  events.stop();
});

test("when it has played it is taken away and the displays are asked for", () => {
  const { calls, events } = make();
  events.play("star");
  mock.timers.tick(lasts("star") - 1);
  assert.equal(events.showing("star"), true);
  mock.timers.tick(1);
  assert.equal(events.showing("star"), false);
  assert.equal(calls.changed, 2);
  assert.deepEqual(events.elements(land), []);
});

test("a function given to play runs in place of the redraw", () => {
  const { calls, events } = make();
  let ran = 0;
  events.play("steam", () => (ran += 1));
  mock.timers.tick(lasts("steam"));
  assert.equal(ran, 1);
  assert.equal(calls.changed, 1);
  assert.equal(events.showing("steam"), false);
});

test("dropping takes it away at once and its timer never fires", () => {
  const { calls, events } = make();
  let ran = 0;
  events.play("tunnel", () => (ran += 1));
  events.drop(["tunnel"]);
  assert.equal(events.showing("tunnel"), false);
  mock.timers.tick(lasts("tunnel") * 2);
  assert.equal(ran, 0);
  assert.equal(calls.changed, 1);
});

test("the sign plays the file of the land it is in", () => {
  const { events } = make();
  events.play("sign");
  const [item] = events.elements(LANDS[2]) as unknown as Item[];
  assert.equal(item.path, `animations/${LANDS[2].id}_sign.anim`);
  events.stop();
});

test("stopping cancels the removals that are pending", () => {
  const { calls, events } = make();
  events.play("train");
  events.play("star");
  events.stop();
  mock.timers.tick(lasts("train") * 2);
  assert.equal(calls.changed, 2);
  assert.equal(events.showing("train"), true);
});

test("the opening plays once, for as long as its frames last, and can be skipped", () => {
  const { events } = make();
  let seated = 0;
  events.play("board", () => (seated += 1));
  assert.equal(events.showing("board"), true);
  assert.equal(events.elements(LANDS[0])[0].id, "board1");
  assert.ok(FRAMES.board * FRAME_MS > 5000 && FRAMES.board * FRAME_MS < 9000, "the opening takes about seven seconds");
  events.drop(["board"]);
  assert.equal(events.showing("board"), false);
  mock.timers.tick(lasts("board"));
  assert.equal(seated, 0, "a skipped opening does not end a second time");
});

test("Winter City is a land of its own, where snow falls instead of rain", () => {
  const city = LANDS.find((land) => land.id === "city");
  assert.ok(city !== undefined);
  assert.equal(city.name, "Winter City");
  assert.equal(city.snow, true);
  assert.equal(LANDS[LANDS.length - 1].id, "city", "it comes after the Snow Pass, before the journey goes round");
});
