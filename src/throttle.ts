// Runs a job at once, then at most once every `gapMs` while it keeps being asked for: the last request is never lost,
// and the BUSY Bar's flash is written rarely. Used for saving, as an app closed from outside gets no word.
import { createTimer } from "./timer.ts";

export interface Throttle {
  /** Runs the job now, or once the gap since the last run is over. */
  request(): void;
  /** Runs the job now, whatever the gap, and drops a run that waits. */
  flush(): void;
  cancel(): void;
}

export function createThrottle(job: () => void, gapMs: number, now: () => number = Date.now): Throttle {
  const timer = createTimer();
  let last = -Infinity;
  const run = (): void => {
    last = now();
    job();
  };
  return {
    request() {
      if (timer.pending) return;
      const wait = last + gapMs - now();
      if (wait <= 0) run();
      else timer.start(wait, run);
    },
    flush() {
      timer.cancel();
      run();
    },
    cancel: () => timer.cancel(),
  };
}
