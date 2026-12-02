// Reading the settings the BUSY Bar keeps (src/config.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { DEFAULTS, parseConfig, sameConfig, type Config } from "../src/config.ts";

test("the settings file's own defaults give the app's defaults", () => {
  const values = { brightness: "bright", journey: "5", weather: "sometimes", clock: false, hour24: false, whistle: true, rails: false, show_tips: "once" };
  assert.deepEqual(parseConfig(values), DEFAULTS);
});

test("each choice is read as the app uses it", () => {
  const c = parseConfig({ brightness: "night", journey: "0", weather: "always", clock: true, hour24: true, whistle: false, rails: true, show_tips: "always" });
  assert.deepEqual(c, { light: 28, stay: 0, weather: "always", clock: true, hour24: true, whistle: false, rails: true, tips: "always" });
  assert.equal(parseConfig({ brightness: "dim" }).light, 55);
  assert.equal(parseConfig({ journey: "30" }).stay, 30);
});

test("anything missing or not understood takes its default", () => {
  assert.deepEqual(parseConfig({}), DEFAULTS);
  const odd = parseConfig({ brightness: "blinding", journey: "soon", weather: "hail", clock: "yes", hour24: "yes", whistle: "no", show_tips: "sometimes" });
  assert.deepEqual(odd, DEFAULTS);
  assert.equal(parseConfig({ journey: "-1" }).stay, DEFAULTS.stay);
  assert.equal(parseConfig({ journey: "9999" }).stay, DEFAULTS.stay);
});

test("two readings are the same only when every setting is", () => {
  assert.ok(sameConfig(DEFAULTS, { ...DEFAULTS }));
  assert.ok(!sameConfig(DEFAULTS, { ...DEFAULTS, clock: true }));
  assert.ok(!sameConfig(DEFAULTS, { ...DEFAULTS, hour24: true }));
  assert.ok(!sameConfig(DEFAULTS, { ...DEFAULTS, tips: "always" }));
  assert.ok(!sameConfig(DEFAULTS, { ...DEFAULTS, light: 55 }));
  // Every field is compared, so a change to any one of them is picked up.
  const other: Config = { light: 28, stay: 0, weather: "never", clock: true, hour24: true, whistle: false, rails: true, tips: "always" };
  for (const key of Object.keys(DEFAULTS) as (keyof Config)[]) assert.ok(!sameConfig(DEFAULTS, { ...DEFAULTS, [key]: other[key] }), key);
});
