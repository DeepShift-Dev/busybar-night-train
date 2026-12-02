// Written by tools/make_art.py: do not edit. The lands, and how many frames each stretch of their layers has.
export interface LandArt {
  readonly id: string;
  readonly name: string;
  /** Snow falls here instead of rain. */
  readonly snow: boolean;
  /** Its sky has a moon, drawn in every phase: files <id>_sky_m0 (new) to <id>_sky_m7; otherwise <id>_sky. */
  readonly moon: boolean;
  /** The side of the front display the clock goes on: the one without the moon. */
  readonly clock: "left" | "right";
  /** Frames of every stretch (section s0, s1, ...) of the far, mid and near layers. */
  readonly far: readonly number[];
  readonly mid: readonly number[];
  readonly near: readonly number[];
}

export const LANDS: readonly LandArt[] = [
  { id: "pine", name: "Pine Hills", snow: false, moon: true, clock: "left", far: [2220, 2040, 2460], mid: [756, 828, 720, 666], near: [222, 192, 252, 204, 168, 192, 240] },
  { id: "plain", name: "Open Plain", snow: false, moon: true, clock: "right", far: [2220, 2040, 2460], mid: [756, 828, 720, 666], near: [216, 252, 180, 288, 216] },
  { id: "coast", name: "The Coast", snow: false, moon: true, clock: "left", far: [2220, 2460, 2040], mid: [756, 720, 828, 666], near: [192, 222, 204, 168, 252] },
  { id: "town", name: "Old Town", snow: false, moon: true, clock: "right", far: [2220, 2460, 2040], mid: [756, 666, 828, 720], near: [216, 252, 222, 288, 168] },
  { id: "snow", name: "Snow Pass", snow: true, moon: false, clock: "right", far: [2220, 2460, 2040], mid: [756, 828, 720, 666], near: [222, 192, 216, 204, 168] },
  { id: "city", name: "Winter City", snow: true, moon: false, clock: "right", far: [2220, 2460, 2040], mid: [756, 828, 720, 666], near: [222, 204, 216, 192, 168] },
];

/** Frames of the things that play once. */
export const FRAMES = { tunnel: 65, steam: 57, train: 53, star: 15, sign: 57, board: 195 } as const;
/**
 * Rain and snow: frames of the loop, of its start, and of each of its stop sections (stop0, stop1, ...), one
 * for every `every` frames of the loop. Stop section k begins on the loop's frame k * every.
 */
export const WEATHER = { rain: { loop: 80, start: 70, stop: 100, every: 4, stops: 20 }, snowfall: { loop: 160, start: 84, stop: 84, every: 4, stops: 40 } } as const;
/** The tunnel covers the whole display between these two of its frames. */
export const TUNNEL_COVERS = { from: 24, to: 40 } as const;
