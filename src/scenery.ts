// The scenery of a land: the sky and the far, mid and near layers, each playing one stretch after another. The
// BUSY Bar plays the stretches; this names the next one for each layer when it is due (journey.ts has the
// timetable) and says what to draw.
import type { LandArt } from "./art.ts";
import { random } from "./chance.ts";
import { LAYERS, advance, depart, firstCall, type LayerName, type Track } from "./journey.ts";
import { moonPhase } from "./moon.ts";
import { createTimer, type Timer } from "./timer.ts";
import type { Element } from "./screen.ts";
import { layerOf, skyOf } from "./views.ts";

/**
 * A layer's timer this far from its time means the BUSY Bar's clock was set, and the timetable no longer holds.
 * A timer that is merely late (a busy bar) costs nothing: the stretch that plays repeats, without a seam.
 */
const CLOCK_JUMP_MS = 30000;

export interface Scenery {
  /** Shows a land from its beginning: every layer starts a first stretch on the same frame. */
  begin(land: LandArt): void;
  /** The sky and the three layers; nothing before the first land has begun. */
  elements(): Element[];
  /** Stops naming stretches. */
  stop(): void;
}

export interface SceneryEvents {
  /** A layer was told its next stretch: the displays need it. */
  changed(): void;
  /** The clock jumped: the land should begin again. */
  jumped(): void;
}

export function createScenery(events: SceneryEvents): Scenery {
  let land: LandArt | null = null;
  let tracks: Record<LayerName, Track> | null = null;
  /** How often a land began: each beginning gets new layer elements (views.ts, layerOf). */
  let generation = 0;
  const timers: Record<LayerName, Timer> = { far: createTimer(), mid: createTimer(), near: createTimer() };

  /** Names the next stretch of a layer at `at`, and comes back when the one after it is due. */
  const follow = (layer: LayerName, at: number): void => {
    timers[layer].start(at - Date.now(), () => {
      if (land === null || tracks === null) return;
      if (Math.abs(Date.now() - at) > CLOCK_JUMP_MS) {
        events.jumped();
        return;
      }
      const next = advance(land, layer, tracks[layer], random);
      events.changed();
      follow(layer, next);
    });
  };

  return {
    begin(next: LandArt): void {
      const now = Date.now();
      land = next;
      generation += 1;
      const fresh: Record<LayerName, Track> = {
        far: depart(next, "far", now, random),
        mid: depart(next, "mid", now, random),
        near: depart(next, "near", now, random),
      };
      tracks = fresh;
      for (const layer of LAYERS) follow(layer, firstCall(next, layer, fresh[layer]));
    },
    elements(): Element[] {
      if (land === null || tracks === null) return [];
      const shown = land;
      const now = tracks;
      // Tonight's moon, asked at every draw: a land the train stays in for days still follows the moon.
      return [skyOf(shown, moonPhase(Date.now())), ...LAYERS.map((layer) => layerOf(shown, layer, now[layer], generation))];
    },
    stop(): void {
      for (const layer of LAYERS) timers[layer].cancel();
    },
  };
}
