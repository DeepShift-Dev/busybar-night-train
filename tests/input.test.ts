// What a control means (src/input.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { decode } from "../src/input.ts";

test("a press held past 0.3 s counts like a short one, so a slow press is never lost", () => {
  for (const action of ["short", "long"]) {
    assert.deepEqual(decode({ key: "start", action }), { kind: "whistle" });
    assert.deepEqual(decode({ key: "ok", action }), { kind: "weather" });
    assert.deepEqual(decode({ key: "back", action }), { kind: "leave" });
  }
});

test("a held button acts once: press, repeat and release count for nothing", () => {
  for (const action of ["press", "repeat", "release"]) assert.equal(decode({ key: "start", action }), null);
});

test("the wheel travels by its turn", () => {
  assert.deepEqual(decode({ key: "encoder", action: "turn", delta: -1 }), { kind: "travel", by: -1 });
});
