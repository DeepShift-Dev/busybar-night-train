// Colors at the picture's brightness. Text, tips and the clock lie above the dimmer, so each is dimmed by its own
// color; the back display is gray, so it fades by its alpha instead.

/** A value from 0 to 255 as two hex digits. */
export function hex(value: number): string {
  const text = Math.round(Math.max(0, Math.min(255, value))).toString(16).toUpperCase();
  return text.length < 2 ? `0${text}` : text;
}

/** A color, #RRGGBB or #RRGGBBAA, at `light` percent of its brightness; its alpha is kept, and is FF when it had none. */
export function dimmed(color: string, light: number): string {
  const channel = (at: number): string => hex((parseInt(color.slice(at, at + 2), 16) * light) / 100);
  const alpha = color.length >= 9 ? color.slice(7, 9) : "FF";
  return `#${channel(1)}${channel(3)}${channel(5)}${alpha}`;
}
