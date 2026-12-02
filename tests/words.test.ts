// The back display's words (src/words.ts). Run: node --test tests/
import assert from "node:assert/strict";
import { test } from "node:test";
import { chosenText, comingText, timeText, weatherText } from "../src/words.ts";

const base = { tunnel: false, bound: "Old Town", next: "Open Plain", stay: 5, leavesAt: 0, now: 0 };

test("in a tunnel it says where the tunnel leads", () => {
  assert.equal(comingText({ ...base, tunnel: true }), "Through a tunnel to Old Town");
});

test("when the train stays it says so", () => {
  assert.equal(comingText({ ...base, stay: 0, leavesAt: 123 }), "Staying in this land");
});

test("it counts whole minutes to the next land, rounding up", () => {
  assert.equal(comingText({ ...base, leavesAt: 4 * 60000 + 1, now: 0 }), "Open Plain in 5 min");
  assert.equal(comingText({ ...base, leavesAt: 60000, now: 0 }), "Open Plain in 1 min");
  assert.equal(comingText({ ...base, leavesAt: 1000, now: 1000 }), "Open Plain is next");
});

test("before the journey begins, the next land is a whole stay away", () => {
  assert.equal(comingText({ ...base, stay: 10, leavesAt: 0 }), "Open Plain in 10 min");
});

test("OK's line names rain or snow, and whether it starts or stops it", () => {
  assert.equal(weatherText(false, false), "LET IT RAIN");
  assert.equal(weatherText(false, true), "STOP THE RAIN");
  assert.equal(weatherText(true, false), "LET IT SNOW");
  assert.equal(weatherText(true, true), "STOP THE SNOW");
});

test("what OK chose is named by the land's weather, and nothing until OK is pressed", () => {
  assert.equal(chosenText(false, null), null);
  assert.equal(chosenText(false, true), "Rain on until you leave");
  assert.equal(chosenText(true, false), "Snow off until you leave");
});

test("on a 24-hour clock the time has two digits for the hour and the minute", () => {
  assert.equal(timeText(new Date(2026, 10, 25, 7, 5), true), "07:05");
  assert.equal(timeText(new Date(2026, 10, 25, 21, 40), true), "21:40");
  assert.equal(timeText(new Date(2026, 10, 25, 0, 15), true), "00:15");
});

test("on a 12-hour clock the time is written as Night Log writes it: plain before noon, a p from noon on", () => {
  const at = (h: number, m: number): string => timeText(new Date(2026, 10, 25, h, m), false);
  assert.equal(at(0, 15), "12:15");
  assert.equal(at(7, 5), "7:05");
  assert.equal(at(11, 59), "11:59");
  assert.equal(at(12, 0), "12:00p");
  assert.equal(at(13, 5), "1:05p");
  assert.equal(at(21, 40), "9:40p");
  assert.equal(at(23, 59), "11:59p");
});
