// Saving at once, then at most every so often (src/throttle.ts). Run: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { createThrottle } from "../src/throttle.ts";

const wait = (ms: number): Promise<void> => new Promise((resolve) => setTimeout(resolve, ms));

test("the first request runs at once; requests in the gap run once, at its end; flush runs now", async () => {
  let runs = 0;
  const throttle = createThrottle(() => (runs += 1), 40);
  throttle.request();
  assert.equal(runs, 1);
  throttle.request();
  throttle.request();
  assert.equal(runs, 1);
  await wait(70);
  assert.equal(runs, 2);
  throttle.request();
  throttle.flush();
  assert.equal(runs, 3);
  await wait(70);
  assert.equal(runs, 3);
  throttle.cancel();
});
