// One land per tunnel (src/ride.ts, tunnelTo), whatever the size of the turn. Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { tunnelTo } from "../src/ride.ts";

test("a turn goes one land on or back, however big the turn", () => {
  assert.equal(tunnelTo(0, 1, 5, false), 1);
  assert.equal(tunnelTo(0, 4, 5, false), 1);
  assert.equal(tunnelTo(2, -1, 5, false), 1);
  assert.equal(tunnelTo(2, -3, 5, false), 1);
});

test("it wraps round the lands both ways", () => {
  assert.equal(tunnelTo(4, 1, 5, false), 0);
  assert.equal(tunnelTo(0, -1, 5, false), 4);
});

test("a turn while the train is in a tunnel, or a turn of nothing, goes nowhere", () => {
  assert.equal(tunnelTo(1, 1, 5, true), null);
  assert.equal(tunnelTo(1, -2, 5, true), null);
  assert.equal(tunnelTo(1, 0, 5, false), null);
});
