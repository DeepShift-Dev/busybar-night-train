// When it rains (or snows): what OK chose, which holds from land to land until the app is left, over any setting;
// else the "Rain and snow" setting; else chance, with showers that come and go while the train stays in a land.
// weatherControl.ts makes it fall.
import type { WeatherSetting } from "./config.ts";
import { between, random } from "./chance.ts";
import { createTimer } from "./timer.ts";
import type { Kind } from "./weather.ts";
import type { WeatherControl } from "./weatherControl.ts";

/** With "At times": how likely rain is in a land, and snow where it snows. */
const RAIN_CHANCE = 0.3;
const SNOW_CHANCE = 0.65;
/** With "At times", while the train stays in a land: this often a shower may begin, or the one falling end. */
const SHOWER_EVERY: readonly [number, number] = [240000, 720000];

export interface Showers {
  /** The train has come to a land (`entering`), or the land begins afresh as it was. */
  arrived(entering: boolean): void;
  /** OK: rain or snow begins, or ends, gently; the choice holds from land to land until the app is left. */
  toggle(): void;
  /** The setting changed: it takes effect at once, unless OK has chosen. */
  settingChanged(setting: WeatherSetting): void;
  /** What OK chose: rain or snow on (true) or off (false); null until OK is pressed. */
  readonly chosen: boolean | null;
  /** Starts the showers that come and go by themselves. */
  start(): void;
  stop(): void;
}

export interface ShowersOptions {
  readonly weather: WeatherControl;
  /** It snows in the land the train is in. */
  readonly snowy: () => boolean;
  readonly setting: () => WeatherSetting;
  readonly inTunnel: () => boolean;
  readonly changed: () => void;
}

export function createShowers(options: ShowersOptions): Showers {
  const { weather, snowy, setting, inTunnel, changed } = options;
  /** What OK last asked for: rain or snow, or none. Null until OK is pressed; it then holds until the app is left. */
  let chosen: boolean | null = null;
  const timer = createTimer();

  const kind = (): Kind => (snowy() ? "snowfall" : "rain");
  const chance = (): number => (snowy() ? SNOW_CHANCE : RAIN_CHANCE);

  const plan = (): void => {
    timer.start(between(SHOWER_EVERY), () => {
      if (chosen === null && setting() === "sometimes" && !inTunnel()) {
        if (weather.falling()) weather.finish(true);
        else if (random() < chance()) weather.start(kind(), true);
        changed();
      }
      plan();
    });
  };

  return {
    arrived(entering) {
      if (!entering) {
        weather.restart(kind());
        return;
      }
      const want = chosen ?? (setting() === "always" || (setting() === "sometimes" && random() < chance()));
      weather.settle(kind(), want);
    },
    toggle() {
      chosen = !weather.falling();
      if (chosen) weather.start(kind(), true);
      else weather.finish(true);
      changed();
    },
    settingChanged(next) {
      if (chosen !== null) return;
      if (next === "always" && !weather.falling()) weather.start(kind(), true);
      if (next === "never" && weather.falling()) weather.finish(true);
    },
    get chosen() {
      return chosen;
    },
    start: plan,
    stop: () => timer.cancel(),
  };
}
