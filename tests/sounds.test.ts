// The sound lengths the app relies on match the sound files (src/lengths.ts, written by tools/make_sounds.py).
// Run: npm test
import assert from "node:assert/strict";
import { statSync } from "node:fs";
import { test } from "node:test";
import { LASTS } from "../src/lengths.ts";

/** A .snd file is 16-bit mono samples at 44100 a second, with no header. */
const BYTES_PER_MS = (44100 * 2) / 1000;

test("every sound's length is the length of its file", () => {
  for (const [name, ms] of Object.entries(LASTS)) {
    const bytes = statSync(new URL(`../src/sounds/${name}.snd`, import.meta.url)).size;
    assert.equal(Math.round(bytes / BYTES_PER_MS), ms, name);
  }
});
