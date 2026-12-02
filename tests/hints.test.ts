// The tips (src/hints.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { CARDS, TURN_GUARD_MS, createHints } from "../src/hints.ts";

function setup() {
  let clock = 0;
  let done = 0;
  const hints = createHints(() => undefined, () => (done += 1), () => clock);
  return { hints, tick: (ms: number) => (clock += ms), done: () => done };
}

test("each press moves on one card and does nothing else; past the last card they end, seen", (t) => {
  const { hints, done } = setup();
  t.after(() => hints.end());
  hints.start();
  assert.equal(hints.card, CARDS[0]);
  hints.step(false);
  assert.equal(hints.card, CARDS[1]);
  hints.step(false);
  assert.equal(hints.card, CARDS[2]);
  assert.equal(done(), 0);
  hints.step(false);
  assert.equal(hints.card, null);
  assert.equal(done(), 1);
});

test("one turn of the wheel moves on one card: the rest of the turn is held back for a moment", (t) => {
  const { hints, tick } = setup();
  t.after(() => hints.end());
  hints.start();
  hints.step(true);
  assert.equal(hints.card, CARDS[0]);
  tick(TURN_GUARD_MS);
  hints.step(true);
  assert.equal(hints.card, CARDS[1]);
  hints.step(true);
  assert.equal(hints.card, CARDS[1]);
});

test("Back puts them away, and they count as seen", () => {
  const { hints, done } = setup();
  hints.start();
  hints.end();
  assert.equal(hints.card, null);
  assert.equal(done(), 1);
  hints.end();
  assert.equal(done(), 1);
});
