// The app's chance (src/chance.ts): seeded from the clock, so each launch takes a different journey. Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { between, seeded } from "../src/chance.ts";

const draw = (seed: number, count: number): number[] => {
  const random = seeded(seed);
  return Array.from({ length: count }, () => random());
};

test("the same seed gives the same numbers, another seed others", () => {
  assert.deepEqual(draw(1764100000000, 5), draw(1764100000000, 5));
  assert.notDeepEqual(draw(1764100000000, 5), draw(1764100000001, 5));
});

test("every number lies from 0 up to 1, spread over the whole range", () => {
  const numbers = draw(42, 2000);
  assert.ok(numbers.every((n) => n >= 0 && n < 1));
  const tenths = new Set(numbers.map((n) => Math.floor(n * 10)));
  assert.equal(tenths.size, 10);
});

test("a wait lies between its two ends", () => {
  for (let i = 0; i < 100; i += 1) {
    const ms = between([150000, 420000]);
    assert.ok(ms >= 150000 && ms <= 420000);
  }
});
