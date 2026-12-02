// The app's two sounds: the whistle, and the wheels on the rails, a short file played again and again while the
// "Rail sounds" setting is on. One sound plays at a time: the rails wait for the whistle to finish.
import { device } from "@shared/device";
import { LASTS } from "./lengths.ts";
import { createTimer } from "./timer.ts";

export { LASTS };
export type Sound = keyof typeof LASTS;

/** A sound that is this near its end is left to end: the BUSY Bar refuses a stop when nothing plays. */
const NEARLY_OVER_MS = 150;
/** While another sound plays, the rails wait this long before trying again. */
const RAILS_RETRY_MS = 400;

export interface Player {
  play(sound: Sound): void;
  /** The rails' sound on or off. */
  rails(on: boolean): void;
  /** Stops every sound, the rails included. */
  stop(): void;
}

export function createPlayer(app: string, report: (err: unknown) => void): Player {
  /** When the sound that plays now ends, in ms since 1970. */
  let until = 0;
  const railsTimer = createTimer();

  const play = (sound: Sound): void => {
    until = Date.now() + LASTS[sound];
    void device.AudioPlay({ application_name: app, path: `sounds/${sound}.snd` }).catch(report);
  };

  const stopSound = (): void => {
    if (Date.now() >= until - NEARLY_OVER_MS) return;
    until = 0;
    // A sound that ended just now makes the BUSY Bar refuse the stop: nothing is wrong, so nothing is reported.
    void device.AudioStop().catch(() => undefined);
  };

  const railsLoop = (): void => {
    if (Date.now() < until) {
      railsTimer.start(RAILS_RETRY_MS, railsLoop);
      return;
    }
    play("rails");
    railsTimer.start(LASTS.rails, railsLoop);
  };

  return {
    play,
    rails(on) {
      railsTimer.cancel();
      if (on) railsLoop();
      else stopSound();
    },
    stop() {
      railsTimer.cancel();
      stopSound();
    },
  };
}
