// Tonight's moon (src/moon.ts) and the sky that shows it (src/views.ts).
// Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import { LANDS } from "../src/art.ts";
import { PHASES, moonPhase } from "../src/moon.ts";
import { skyOf } from "../src/views.ts";

test("known moons of April 2024 land on their drawings", () => {
  assert.equal(moonPhase(Date.UTC(2024, 3, 8, 18, 21)), 0); // new: the total eclipse
  assert.equal(moonPhase(Date.UTC(2024, 3, 15, 19, 13)), 2); // first quarter
  assert.equal(moonPhase(Date.UTC(2024, 3, 23, 23, 49)), 4); // full
  assert.equal(moonPhase(Date.UTC(2024, 4, 1, 11, 27)), 6); // last quarter
});

test("a crescent between new and first quarter, a gibbous between full and last quarter", () => {
  assert.equal(moonPhase(Date.UTC(2024, 3, 12, 0, 0)), 1);
  assert.equal(moonPhase(Date.UTC(2024, 3, 27, 12, 0)), 5);
});

test("the phase always names a drawing, even before the counting date", () => {
  for (let day = -400; day < 400; day += 3) {
    const phase = moonPhase(Date.UTC(2000, 0, 1) + day * 86400000);
    assert.ok(Number.isInteger(phase) && phase >= 0 && phase < PHASES, `${day}: ${phase}`);
  }
});

test("every land's sky file exists for every phase", () => {
  for (const land of LANDS) {
    for (let phase = 0; phase < PHASES; phase++) {
      const sky = skyOf(land, phase) as unknown as { path: string };
      assert.ok(existsSync(new URL(`../src/${sky.path}`, import.meta.url)), sky.path);
    }
  }
});

test("a land with a moon names tonight's sky; Snow Pass has none", () => {
  const pine = LANDS.find((land) => land.id === "pine")!;
  const snow = LANDS.find((land) => land.id === "snow")!;
  assert.equal((skyOf(pine, 3) as unknown as { path: string }).path, "animations/pine_sky_m3.anim");
  assert.equal((skyOf(snow, 3) as unknown as { path: string }).path, "animations/snow_sky.anim");
});
