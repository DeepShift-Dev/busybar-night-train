// The things that happen now and then by themselves: another train rushing past on the next track, a shooting star.
import type { Events } from "./events.ts";
import { between } from "./chance.ts";
import { createTimer } from "./timer.ts";

/** Another train passes this often, in ms: somewhere between the two. */
const TRAIN_EVERY: readonly [number, number] = [150000, 420000];
/** A shooting star falls this often, in ms. */
const STAR_EVERY: readonly [number, number] = [50000, 200000];

export interface Ambience {
  start(): void;
  stop(): void;
}

export function createAmbience(events: Events): Ambience {
  const trainTimer = createTimer();
  const starTimer = createTimer();

  const planTrain = (): void => {
    trainTimer.start(between(TRAIN_EVERY), () => {
      // Not across the tunnel's mouth, and not over the land's sign.
      if (!events.showing("tunnel") && !events.showing("sign")) events.play("train");
      planTrain();
    });
  };

  const planStar = (): void => {
    starTimer.start(between(STAR_EVERY), () => {
      if (!events.showing("tunnel")) events.play("star");
      planStar();
    });
  };

  return {
    start() {
      planTrain();
      planStar();
    },
    stop() {
      trainTimer.cancel();
      starTimer.cancel();
    },
  };
}
