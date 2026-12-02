// Which stretch of scenery each layer plays, and when the next is due. No drawing here: this is the timetable.
//
// A layer's animation file is cut into stretches (sections s0, s1, ...). Every stretch starts and ends on the same
// plain ground, so they can follow each other in any order. The firmware plays a stretch by itself; the app only
// has to name the next one before the one that plays ends, with `await_previous_end`, and the firmware goes on
// with it on the frame after the last. The app names it halfway through, so it has half a stretch of slack either
// way if its clock and the display's frames ever disagree; and if it were ever late, the stretch would simply play
// once more, without a seam.
import type { LandArt } from "./art.ts";

/** The firmware plays 25 frames a second. */
export const FRAME_MS = 40;
/** A little longer than an animation that plays once takes, before its element is taken away. */
export const AFTER_END_MS = 240;

export type LayerName = "far" | "mid" | "near";
export const LAYERS: readonly LayerName[] = ["far", "mid", "near"];

export interface Track {
  /** The stretch that was named last: it plays now, or starts when the one before it ends. */
  stretch: number;
  /** False for the first stretch of a land, which starts at once. */
  awaited: boolean;
  /** When the stretch named last ends, in ms since 1970. */
  until: number;
  /** The stretches still to come before all of them have been seen, in the order they will play. */
  bag: number[];
}

/** The stretches 0..count-1 in a random order that does not begin with `not`. */
export function shuffled(count: number, not: number, random: () => number): number[] {
  const bag: number[] = [];
  for (let i = 0; i < count; i += 1) bag.push(i);
  for (let i = count - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    const held = bag[i];
    bag[i] = bag[j];
    bag[j] = held;
  }
  if (count > 1 && bag[0] === not) {
    bag[0] = bag[count - 1];
    bag[count - 1] = not;
  }
  return bag;
}

/** A layer as the train enters a land: a first stretch, starting now. */
export function depart(land: LandArt, layer: LayerName, now: number, random: () => number): Track {
  const bag = shuffled(land[layer].length, -1, random);
  const stretch = bag.shift() ?? 0;
  return { stretch, awaited: false, until: now + land[layer][stretch] * FRAME_MS, bag };
}

/** Names the stretch after the one that plays; returns when the one after that should be named. */
export function advance(land: LandArt, layer: LayerName, track: Track, random: () => number): number {
  if (track.bag.length === 0) track.bag = shuffled(land[layer].length, track.stretch, random);
  const next = track.bag.shift() ?? 0;
  const lasts = land[layer][next] * FRAME_MS;
  const starts = track.until;
  track.stretch = next;
  track.awaited = true;
  track.until = starts + lasts;
  return starts + lasts / 2;
}

/** When to name the stretch after the first one: halfway through it. */
export function firstCall(land: LandArt, layer: LayerName, track: Track): number {
  return track.until - (land[layer][track.stretch] * FRAME_MS) / 2;
}
