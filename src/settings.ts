// The settings as the BUSY Bar keeps them: read at the start and again every few seconds, so a change made in the
// BUSY Bar's web page shows without a restart. config.ts says what each value means.
import { loadValues } from "@shared/settings";
import { DEFAULTS, parseConfig, sameConfig, type Config } from "./config.ts";
import { createTimer } from "./timer.ts";

/** How often the settings are read again, so a change shows within 5 s; each read is one small request to the bar. */
const READ_EVERY_MS = 4000;

/** The settings as saved on the BUSY Bar; null when it did not answer. */
async function readSettings(): Promise<Config | null> {
  const values = await loadValues();
  return values === null ? null : parseConfig(values);
}

/**
 * Calls `use` with the settings at the start (the defaults, should the bar not answer) and again whenever they
 * change, whatever became of the last reading. Returns the function that stops it.
 */
export function watchSettings(use: (config: Config, first: boolean) => void, report: (err: unknown) => void): () => void {
  const timer = createTimer();
  let current: Config | null = null;
  let stopped = false;

  const take = (config: Config): void => {
    const first = current === null;
    if (current !== null && sameConfig(current, config)) return;
    current = config;
    use(config, first);
  };

  const readAgain = (): void => {
    timer.start(READ_EVERY_MS, () => {
      void readSettings()
        .then((loaded) => {
          if (!stopped && loaded !== null) take(loaded);
        })
        .catch(report)
        .then(() => {
          if (!stopped) readAgain();
        });
    });
  };

  void readSettings()
    .catch((err: unknown) => {
      report(err);
      return null;
    })
    .then((loaded) => {
      if (stopped) return;
      take(loaded ?? DEFAULTS);
      readAgain();
    });

  return () => {
    stopped = true;
    timer.cancel();
  };
}
