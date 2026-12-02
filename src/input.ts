// What a control means. Pure, so the rules can be tested away from the bar.

/** A control used: the wheel turned (on to another land), Start (the whistle), OK (rain or snow), Back (leave). */
export type Intent =
  | { readonly kind: "travel"; readonly by: number }
  | { readonly kind: "whistle" }
  | { readonly kind: "weather" }
  | { readonly kind: "leave" };

/** The part of a BUSY Bar input event the app reads. */
export interface InputEvent {
  readonly key: "encoder" | "ok" | "start" | "back";
  readonly action: string;
  readonly delta?: number;
}

/**
 * A button sends press, then short or long (held past 0.3 s), then release, and repeat while it is held. Short and
 * long both count as one use of the button, so a slow press in the dark is never lost; press, repeat and release
 * count for nothing, so a held button acts once. No button has a hold of its own.
 */
export function decode(event: InputEvent): Intent | null {
  if (event.key === "encoder") return { kind: "travel", by: event.delta ?? 0 };
  if (event.action !== "short" && event.action !== "long") return null;
  if (event.key === "start") return { kind: "whistle" };
  if (event.key === "ok") return { kind: "weather" };
  return { kind: "leave" };
}
