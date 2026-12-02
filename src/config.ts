// The app's settings (src/appmeta/settings.json) as the app uses them, read from the values the BUSY Bar keeps.
// Pure, so it can be tested without a BUSY Bar; main.ts asks the BUSY Bar for the values.

export type WeatherSetting = "sometimes" | "never" | "always";
/** The "Show tips" setting: the first launch only, or every launch. */
export type TipsSetting = "once" | "always";

export interface Config {
  /** How bright the picture is, in percent. */
  readonly light: number;
  /** Minutes in a land before a tunnel takes the train to the next; 0 stays for good. */
  readonly stay: number;
  readonly weather: WeatherSetting;
  /** The time in a corner of the front display. */
  readonly clock: boolean;
  /** The clock in 24-hour time (21:40) rather than 12-hour (9:40p). */
  readonly hour24: boolean;
  readonly whistle: boolean;
  readonly rails: boolean;
  readonly tips: TipsSetting;
}

/** The brightness setting's choices, in percent of full. */
const LIGHT: Readonly<Record<string, number>> = { bright: 100, dim: 55, night: 28 };
/** The longest stay the settings offer, in minutes; anything above it is not a value the file allows. */
const MAX_STAY_MINUTES = 120;

export const DEFAULTS: Config = { light: 100, stay: 5, weather: "sometimes", clock: false, hour24: false, whistle: true, rails: false, tips: "once" };

/** The settings from the values the BUSY Bar answered with; anything missing or not understood takes its default. */
export function parseConfig(values: Readonly<Record<string, unknown>>): Config {
  const stay = Number(values.journey);
  const weather = values.weather;
  return {
    light: LIGHT[String(values.brightness)] ?? DEFAULTS.light,
    stay: Number.isFinite(stay) && stay >= 0 && stay <= MAX_STAY_MINUTES ? stay : DEFAULTS.stay,
    weather: weather === "never" || weather === "always" ? weather : "sometimes",
    clock: values.clock === true,
    hour24: values.hour24 === true,
    whistle: values.whistle !== false,
    rails: values.rails === true,
    tips: values.show_tips === "always" ? "always" : "once",
  };
}

/** Whether two readings of the settings are the same, field by field: a setting added later is compared too. */
export function sameConfig(a: Config, b: Config): boolean {
  return (Object.keys(a) as (keyof Config)[]).every((key) => a[key] === b[key]);
}
