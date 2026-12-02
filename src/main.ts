// Night Train: a window seat on a night train. It opens in your own private car: into the booth by the window, where a
// coffee is steaming, a turn to the glass, and the land outside; any control but Back skips that.
//
//   Wheel   on to the next land, or back to the one before: the train goes through a tunnel and comes out there,
//           one land per tunnel; a turn while in the tunnel does nothing
//   Start   the whistle: a sound, and steam that blows back past the window
//   OK      rain (or snow, where it snows) on or off: it begins and ends gradually, and keeps falling from land
//           to land until OK is pressed again
//   Back    leave
//
// The picture is four animations one over another (sky, far, mid, near) that the BUSY Bar plays by itself, 25
// frames a second. This file only wires the parts together:
//
//   ride.ts        the journey from land to land, and the scenery of the land the window shows
//   showers.ts     when it rains or snows; weatherControl.ts makes it fall
//   events.ts      the things that play once: the opening, steam, the tunnel, the land's sign, another train, a
//                  shooting star
//   ambience.ts    the other train and the shooting stars, now and then
//   hints.ts       the tips of the first launch           input.ts    what a control means
//   settings.ts    the settings, read again while the app runs
//   views.ts       the elements on the two displays       screen.ts   sends only what changed
//   sound.ts       the whistle and the rails
import { device } from "@shared/device";
import manifest from "./appmeta/manifest.json";
import { createAmbience } from "./ambience.ts";
import { DEFAULTS, type Config } from "./config.ts";
import { createEvents } from "./events.ts";
import { createHints } from "./hints.ts";
import { decode, type Intent } from "./input.ts";
import { createRide } from "./ride.ts";
import { createScreen, type Element } from "./screen.ts";
import { watchSettings } from "./settings.ts";
import { createShowers } from "./showers.ts";
import { createPlayer } from "./sound.ts";
import { hintSeen, markHintSeen, saveLand, savedLand } from "./store.ts";
import { createThrottle } from "./throttle.ts";
import { createTimer } from "./timer.ts";
import { backOf, clockOf, dimmerOf, hintFront, waitingFront } from "./views.ts";
import { createWeatherControl } from "./weatherControl.ts";
import { chosenText, weatherText } from "./words.ts";

const APP = manifest.id;

const MINUTE_MS = 60000;
/**
 * The land is written at once when the train sets off for another or comes to one, then at most this often: an app
 * closed from outside (another app, a BUSY session) gets no word, and every write rewrites the BUSY Bar's flash.
 */
const SAVE_GAP_MS = 2000;
/** The tips come up this long after the scenery, in a draw of their own: text sent with a whole new picture can vanish. */
const TIPS_AFTER_MS = 600;
/** Controls used before the settings are read are kept, this many at most, and used once they are. */
const EARLY_MOST = 8;
/** The minute's redraw comes this long after the minute, so the clock has surely turned. */
const MINUTE_NUDGE_MS = 50;

function main(): void {
  const report = (err: unknown): void => console.error(`${APP}: ${err instanceof Error ? err.message : String(err)}`);

  let config: Config = DEFAULTS;
  /** False until the settings were read once. */
  let ready = false;
  let stopped = false;
  /** Controls used before the settings were read: used, in order, once they are. */
  const early: Intent[] = [];
  /** The land's sign waits for the tips to end, so it shows over the land and not under a card. */
  let signWaits = false;

  // Each part calls `changed` when the displays need it; `draw`, below, works out what to show.
  const changed = (): void => draw();
  const player = createPlayer(APP, report);
  const weather = createWeatherControl(changed);
  const events = createEvents(changed);
  const ride = createRide({
    events,
    startIn: savedLand(),
    stay: () => config.stay,
    arrived: (entering) => {
      showers.arrived(entering);
      saving.request();
    },
    changed,
  });
  const showers = createShowers({
    weather,
    snowy: () => ride.land.snow,
    setting: () => config.weather,
    inTunnel: () => events.showing("tunnel"),
    changed,
  });
  const ambience = createAmbience(events);
  const hints = createHints(changed, tipsDone);
  const minuteTimer = createTimer();
  const tipsTimer = createTimer();
  const saving = createThrottle(keepLand, SAVE_GAP_MS);
  const screen = createScreen(APP, device, {
    report,
    // A failed draw leaves the displays in an unknown state: the land begins afresh.
    lost: () => {
      if (!stopped && ready) ride.recover();
    },
  });

  /** Shows what is happening now on both displays; only what changed is sent. */
  function draw(): void {
    if (stopped) return;
    if (!ready) {
      screen.show(waitingFront());
      return;
    }
    const now = new Date();
    const land = ride.land;
    const frame: Element[] = backOf({
      land: land.name,
      now,
      hour24: config.hour24,
      coming: ride.coming(now.getTime()),
      weather: weatherText(land.snow, weather.falling()),
      chosen: chosenText(land.snow, showers.chosen),
      light: config.light,
    });
    const dimmer = dimmerOf(config.light);
    if (dimmer !== null) frame.push(dimmer);
    frame.push(...ride.elements());
    const rain = weather.element();
    if (rain !== null) frame.push(rain);
    frame.push(...events.elements(land));
    const card = hints.card;
    // A tip lies over the moving scenery; the clock waits for the tips to end.
    // The clock waits for the opening too: text over a picture as large as the display can vanish.
    if (card !== null) frame.push(...hintFront(card, config.light));
    else if (config.clock && !events.showing("board")) frame.push(...clockOf(now, config.hour24, config.light, land.clock));
    screen.show(frame);
  }

  /**
   * The journey begins: the land, rolling already under the opening, and the things that happen now and then. The
   * land's sign comes when you have taken your seat (seated, below).
   */
  function setOff(): void {
    ride.begin(false);
    ambience.start();
    showers.start();
    player.rails(config.rails);
    events.play("board", seated);
  }

  /**
   * The opening ended, by itself or skipped by a control: the tips come up now, or else the land's sign, as the
   * journey's first moment.
   */
  function seated(): void {
    if (stopped) return;
    if (signWaits) tipsTimer.start(TIPS_AFTER_MS, () => hints.start());
    else if (!events.showing("tunnel")) events.play("sign");
    draw();
  }

  /**
   * On every minute of the clock, for the clocks, and on every whole minute before the next tunnel, for the back
   * display's "in 4 min": whichever comes first.
   */
  function planMinute(): void {
    const now = Date.now();
    let wait = MINUTE_MS - (now % MINUTE_MS);
    if (ride.leavesAt > now) wait = Math.min(wait, (ride.leavesAt - now) % MINUTE_MS || MINUTE_MS);
    minuteTimer.start(wait + MINUTE_NUDGE_MS, () => {
      draw();
      planMinute();
    });
  }

  /**
   * Start: the whistle, and steam blowing back past the window, in a tunnel too; the steam shows with the sound off.
   * Start during a whistle blows it again from the beginning, so no press goes unanswered.
   */
  function whistle(): void {
    if (config.whistle) player.play("whistle");
    events.play("steam");
  }

  /** The tips ended, by the last card or by Back: they are seen, and the land's sign shows now. */
  function tipsDone(): void {
    try {
      markHintSeen();
    } catch (err) {
      report(err);
    }
    if (signWaits && !stopped && !events.showing("tunnel")) events.play("sign");
    signWaits = false;
  }

  /** The settings as just read. Nothing here restarts the land: brightness is a dimming layer over it. */
  function useSettings(loaded: Config, first: boolean): void {
    const before = config;
    config = loaded;
    ready = true;
    if (first) {
      planMinute();
      // "Show tips: Always" shows them at every launch; settings that could not be read count as "Once".
      signWaits = loaded.tips === "always" || !hintSeen();
      setOff();
      for (const intent of early.splice(0)) use(intent);
      return;
    }
    if (before.stay !== loaded.stay && !events.showing("tunnel")) ride.planNext();
    if (before.weather !== loaded.weather) showers.settingChanged(loaded.weather);
    if (before.rails !== loaded.rails) player.rails(loaded.rails);
    draw();
  }

  /** Remembers the land, for the next launch: the one the train is in or, in a tunnel, the one it is bound for. */
  function keepLand(): void {
    try {
      saveLand(ride.bound.id);
    } catch (err) {
      report(err);
    }
  }

  function leave(): void {
    stopped = true;
    saving.flush();
    stopWatching();
    minuteTimer.cancel();
    tipsTimer.cancel();
    ride.stop();
    showers.stop();
    ambience.stop();
    weather.stop();
    events.stop();
    player.stop();
    screen.close();
    // Not from inside the handler: with nothing else left, the unbind ends the app while this still runs.
    setTimeout(unbind, 0);
  }

  function act(intent: Intent): void {
    switch (intent.kind) {
      case "travel":
        ride.travel(intent.by);
        saving.request();
        break;
      case "whistle":
        whistle();
        break;
      case "weather":
        showers.toggle();
        break;
      case "leave":
        leave();
        break;
    }
  }

  /**
   * A control used. During the opening it skips the opening and does nothing else. While the tips show, it moves on
   * one card and does nothing else, and Back puts them away and stays; a control used just before the first card
   * shows brings it up at once.
   */
  function use(intent: Intent): void {
    if (stopped) return;
    if (events.showing("board")) {
      // Any control but Back skips the opening: you are in your seat at once.
      if (intent.kind === "leave") {
        leave();
        return;
      }
      events.drop(["board"]);
      seated();
      return;
    }
    const tips = tipsTimer.pending || hints.card !== null;
    if (tips && intent.kind === "leave") {
      // Back puts the tips away and stays. Firmware 1.3.1 has cleared the displays on that Back: they are drawn
      // afresh, and the land begins again from the start, as the journey does.
      tipsTimer.cancel();
      screen.reset();
      ride.restart();
      if (hints.card !== null) hints.end();
      else tipsDone();
      return;
    }
    if (tipsTimer.pending) {
      tipsTimer.cancel();
      hints.start();
      return;
    }
    if (hints.card !== null) {
      hints.step(intent.kind === "travel");
      return;
    }
    act(intent);
  }

  const unbind = listen("input", (event) => {
    if (stopped) return;
    const intent = decode(event);
    if (intent === null) return;
    // Before the settings are read there is no journey yet: the control waits for it, except Back, which leaves.
    if (!ready && intent.kind !== "leave") {
      if (early.length < EARLY_MOST) early.push(intent);
      return;
    }
    use(intent);
  });

  const stopWatching = watchSettings(useSettings, report);
  draw();
}

main();
