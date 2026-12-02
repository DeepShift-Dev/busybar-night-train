// The screen helper (src/screen.ts) against a stand-in for the BUSY Bar. Firmware 1.5.1 refuses clears (409) while a
// BUSY or custom timer runs, and draws while a timer is active or paused: the app must go on quietly and catch up once
// the bar lets it. Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { OFF_X, createScreen, refused, type DisplayClient, type Element, type ScreenEvents } from "../src/screen.ts";

const TIMING = { retryFirstMs: 5, retryMaxMs: 20, clearAgainMs: 30 };
const wait = (ms: number): Promise<void> => new Promise((done) => setTimeout(done, ms));
const text = (id: string, words: string): Element => ({ id, type: "text", text: words, x: 1, y: 1, font: "small", color: "#FFFFFFFF" });
const words = (element: Element | undefined): string | undefined => (element?.type === "text" ? element.text : undefined);

/** An error as the device client throws it for an HTTP answer that is not 2xx. */
const httpError = (status: number): Error => Object.assign(new Error(`HTTP ${status}`), { status });

/**
 * A bar that keeps its elements by id. While `timerRuns` it answers 409 to every clear, and while `timerHolds` to every
 * draw as well; `drawFails` fails draws with a 500.
 */
function fakeBar() {
  const elements = new Map<string, Element>();
  const calls: string[] = [];
  const bar = {
    timerRuns: false,
    timerHolds: false,
    drawFails: false,
    elements,
    calls,
    client: {
      async DisplayDraw(params) {
        calls.push(`draw ${(params.elements ?? []).map((e) => e.id).join(",")}`);
        if (bar.timerHolds) throw httpError(409);
        if (bar.drawFails) throw httpError(500);
        for (const e of params.elements ?? []) elements.set(e.id, e);
      },
      async DisplayClear(params) {
        calls.push(`clear ${params.element_ids?.join(",") ?? "all"}`);
        if (bar.timerRuns || bar.timerHolds) throw httpError(409);
        if (params.element_ids === undefined) elements.clear();
        else for (const id of params.element_ids) elements.delete(id);
      },
    } satisfies DisplayClient,
  };
  return bar;
}

function recorder() {
  const said = { errors: [] as unknown[], lost: 0 };
  const events: ScreenEvents = {
    report: (err) => said.errors.push(err),
    lost: () => {
      said.lost += 1;
    },
  };
  return { said, events };
}

test("a refused clear does not stop the drawing, and the leftovers go once the bar allows it", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());

  screen.show([text("steam0", "steam"), text("clock", "21:04")]);
  await wait(5);
  assert.deepEqual([...bar.elements.keys()].sort(), ["clock", "steam0"]);

  // A BUSY session starts: the next frame drops the steam, whose clear is refused.
  bar.timerRuns = true;
  screen.show([text("sign0", "Old Town"), text("clock", "21:04")]);
  await wait(5);
  assert.ok(bar.elements.has("sign0"), "the new frame is drawn");
  assert.equal(said.errors.length, 0, "an expected refusal is not an error");
  assert.equal(said.lost, 0, "a refused clear is not a lost display");

  // Still refused: frames keep coming through, and nothing is said.
  screen.show([text("sign0", "Old Town"), text("clock", "21:05")]);
  await wait(5);
  assert.equal(words(bar.elements.get("clock")), "21:05");
  await wait(40);
  assert.equal(said.errors.length, 0);
  assert.ok(bar.elements.has("steam0"), "the leftover stays while the bar refuses");

  // The session ends: with no new frame, the next try clears everything and draws the newest frame whole.
  bar.timerRuns = false;
  await wait(50);
  assert.deepEqual([...bar.elements.keys()].sort(), ["clock", "sign0"]);
  assert.equal(words(bar.elements.get("clock")), "21:05");
  screen.close();
});

test("a failed draw is said, the app is told, and the frame is sent whole once the bar draws again", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());
  screen.show([text("a", "1")]);
  await wait(5);

  bar.drawFails = true;
  screen.show([text("a", "1"), text("b", "2")]);
  await wait(60);
  // Tried again and again, as a BUSY session that holds the displays would make it, but said only once.
  assert.ok(bar.calls.filter((call) => call === "draw a,b").length >= 3);
  assert.equal(said.lost, 1);
  assert.equal(said.errors.length, 1);

  bar.drawFails = false;
  await wait(60);
  // The display was cleared and both elements sent again, though "a" had not changed.
  assert.deepEqual([...bar.elements.keys()].sort(), ["a", "b"]);
  assert.ok(bar.calls.includes("clear all"));
  assert.equal(bar.calls.at(-1), "draw a,b");
  screen.close();
});

test("a refused draw (a timer holds the displays) is kept and sent again whole, quietly, without the land starting over", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());
  screen.show([text("land", "pines"), text("clock", "21:04")]);
  await wait(5);

  bar.timerHolds = true;
  screen.show([text("land", "pines"), text("clock", "21:05")]);
  await wait(5);
  screen.show([text("land", "pines"), text("clock", "21:06")]);
  await wait(80);
  assert.ok(bar.calls.filter((call) => call.startsWith("draw")).length >= 3, "tried again while refused");
  assert.equal(said.errors.length, 0, "an expected refusal is not an error");
  assert.equal(said.lost, 0, "nor a lost display: the land does not begin afresh");
  assert.equal(words(bar.elements.get("clock")), "21:04", "nothing was drawn while refused");

  // The timer ends: the newest frame goes, whole.
  bar.timerHolds = false;
  bar.calls.length = 0;
  await wait(50);
  assert.equal(words(bar.elements.get("clock")), "21:06");
  assert.deepEqual(bar.calls, ["clear all", "draw land,clock"]);
  screen.close();
});

test("only a 409 or a low-priority answer counts as refused", () => {
  assert.equal(refused(httpError(409)), true);
  assert.equal(refused(new Error("Low priority: display is busy")), true);
  assert.equal(refused(httpError(500)), false);
  assert.equal(refused(new Error("HTTP 4090")), false);
  assert.equal(refused(null), false);
});

test("a failed draw while clears are refused still draws the whole frame when the bar allows drawing", async (t) => {
  const bar = fakeBar();
  const { events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());
  bar.timerRuns = true;
  bar.drawFails = true;
  screen.show([text("a", "1"), text("b", "2")]);
  await wait(5);
  bar.drawFails = false;
  await wait(60);
  assert.deepEqual([...bar.elements.keys()].sort(), ["a", "b"]);
  screen.close();
});

test("with nothing refused, only changed elements are sent, and gone ones moved off with them, then cleared by id", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());
  screen.show([text("a", "1"), text("b", "2")]);
  await wait(5);
  screen.show([text("a", "1"), text("c", "3")]);
  await wait(5);
  assert.deepEqual(bar.calls, ["draw a,b", "draw c,b", "clear b"]);
  assert.equal(said.errors.length, 0);
  screen.close();
});

test("nothing is sent after close", async (t) => {
  const bar = fakeBar();
  const { events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());
  screen.close();
  screen.show([text("a", "1")]);
  await wait(5);
  assert.deepEqual(bar.calls, []);
});

test("after a reset (firmware 1.3.1's short Back cleared the app) the next frame clears and is sent whole, and nothing is said", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());

  screen.show([text("land", "pines"), text("h0", "Press OK")]);
  await wait(5);
  // The firmware clears everything on Back; the app does not know which ids are gone.
  bar.elements.clear();
  screen.reset();
  bar.calls.length = 0;
  screen.show([text("land", "pines")]);
  await wait(10);
  assert.deepEqual(bar.calls, ["clear all", "draw land"]);
  assert.deepEqual([...bar.elements.keys()], ["land"]);
  assert.equal(said.errors.length, 0);
});

test("a clear that a reset overtook may fail without a word", async (t) => {
  const bar = fakeBar();
  const { said, events } = recorder();
  const client: DisplayClient = {
    DisplayDraw: (params) => bar.client.DisplayDraw(params),
    async DisplayClear(params) {
      if (params.element_ids !== undefined) {
        // The Back comes while this clear is on its way, and the bar no longer has the element.
        screen.reset();
        throw new Error("one of element_ids is non-existent");
      }
      return bar.client.DisplayClear(params);
    },
  };
  const screen = createScreen("app", client, events, TIMING);
  t.after(() => screen.close());
  screen.show([text("land", "pines"), text("h0", "Press OK")]);
  await wait(5);
  screen.show([text("land", "pines")]);
  await wait(10);
  screen.show([text("land", "pines"), text("clock", "9:40p")]);
  await wait(10);
  assert.equal(said.errors.length, 0);
  assert.equal(said.lost, 0);
  assert.deepEqual([...bar.elements.keys()].sort(), ["clock", "land"]);
});

test("a frame changes in one request: the gone elements move off the display in it, and are cleared after", async (t) => {
  const bar = fakeBar();
  const { events } = recorder();
  const screen = createScreen("app", bar.client, events, TIMING);
  t.after(() => screen.close());

  screen.show([text("h0", "Turn"), text("clock", "21:04")]);
  await wait(5);
  bar.calls.length = 0;
  const frames: Element[][] = [];
  const draw = bar.client.DisplayDraw;
  bar.client.DisplayDraw = async (params) => {
    frames.push(params.elements ?? []);
    return draw(params);
  };

  screen.show([text("sign0", "Old Town"), text("clock", "21:04")]);
  await wait(5);
  // No clear before the draw; the draw carries the new element and the gone one, moved off; then the clear.
  assert.deepEqual(bar.calls, ["draw sign0,h0", "clear h0"]);
  const moved = frames[0].find((e) => e.id === "h0");
  assert.equal(moved?.x, OFF_X);
  assert.equal(moved?.type, "text", "moved as it is, type and all");
  assert.equal(words(moved), "Turn");
  assert.deepEqual([...bar.elements.keys()].sort(), ["clock", "sign0"]);

  // Wanted again in the next frame: drawn again at its own x.
  screen.show([text("h0", "Turn"), text("clock", "21:04")]);
  await wait(5);
  assert.equal(bar.elements.get("h0")?.x, 1);
});
