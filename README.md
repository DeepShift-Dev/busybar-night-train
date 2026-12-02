# Night Train

A window seat on a night train: six pixel-art lands roll past in layers, reshuffled as you ride so they never loop.

![The Snow Pass: the northern lights over a woodcutter's hut](screenshots/front-7@8x.png)

![The opening: your private car, the booth by the window](screenshots/front-9@8x.png)

![The opening: a cup of coffee steaming on the booth's table](screenshots/front-10@8x.png)

![Winter City: the great tree in the square, a hot-drinks stall, snow on every roof](screenshots/front-11@8x.png)

![The opening: the window opens onto the land](screenshots/front-14@8x.png)

![Old Town: lit windows and a kiosk open late](screenshots/front-13@8x.png)

![Pine Hills: pines, the mountains and a campfire](screenshots/front-8@8x.png)

![The Coast: beach huts, a gull on a post, waves breaking](screenshots/front-12@8x.png)

![Open Plain: houses with their windows lit, a lamp by the lane](screenshots/front-15@8x.png)

![A first-launch tip: press Start to blow the whistle](screenshots/front-16@8x.png)

The back display:

![The back display: the land, the time, the next land and every control](screenshots/back-1@8x.png)

![The back display after OK: what OK chose holds until you leave](screenshots/back-2@8x.png)

![The back display in Winter City](screenshots/back-3@8x.png)

In motion: the opening in the private car, then Pine Hills rolling by (put together from the app's own animation
frames, as the front display shows them).

![Night Train on the BUSY Bar's front display: the opening, then Pine Hills](media/night-train.gif)

Night Train is an ambient picture for the BUSY Bar's 72x16 front display. Stars stand still, mountains drift, hills
roll and the trees by the track rush past, each layer at its own speed. Every land has its own small life: a campfire
by a lake, an owl that blinks, a car on a lane, waves on the shore, a cat on a wall, skaters on a frozen lake, a big
wheel turning over a snowy city. Turn the wheel and the train goes through a tunnel into the next land. It needs no
setup, no account and no network.

It opens in your own private car: you step into a lounge panelled in dark wood and lit by lamps, take your place in
the booth by the window, where a cup of coffee is steaming beside a little table lamp, then turn to the glass and lean
in, and the land is outside (about eight seconds; any control but Back skips it).

## Controls

| Control | What it does |
| --- | --- |
| Wheel | On to the next land, or back to the one before, through a tunnel: one land per tunnel, however far you turn, and a turn while in the tunnel does nothing |
| Start/Pause | The whistle, and steam blowing back past the window; pressed again, it blows again |
| OK | Rain on or off (snow in the Snow Pass and Winter City): it begins and ends gradually, and what you chose holds from land to land, over the "Rain and snow" setting, until you leave |
| Back | Leave; the train is in the same land next time |

During the opening, any control but Back skips it and does nothing else. A press held a moment too long counts like
a short one. The back display shows the land, the time, when the next land
comes, what OK chose ("Snow on until you leave"), and a help line naming every control
(`START: WHISTLE   OK: LET IT SNOW` / `TURN: CHANGE LAND   BACK: LEAVE`). A first launch shows three short tips over
the moving scenery, one control each with a picture of its button: each press moves on one tip and does nothing else,
Back puts them away, and they come back next time if the app was closed before they ended. "Show tips: Always" shows
them at every launch.

## Settings

Brightness (Bright, Dim, Night), how often a tunnel takes the train to a new land (or never), rain and snow
(at times, never, always), a small clock on the picture in 12-hour time (9:40p) or 24-hour time (21:40), the whistle's
sound, the rail sounds, and Show tips (Once, Always). They are in `src/appmeta/settings.json`, can be changed on the
BUSY Bar (Apps, Night Train, Setup) or in its web page, and the app picks a change up within five seconds. Brightness dims
everything the app draws: the picture, the clock, the tips and the back display.

## How it works

- **The BUSY Bar plays the picture; the app only names files.** A land is four animations as large as the display,
  one over another (sky, far, mid, near), played by the firmware at 25 frames a second. The app wakes only to name
  what comes next.
- **The landscape is never a loop.** Each layer's file is cut into stretches (sections). Every stretch starts and
  ends on the same plain ground, so any can follow any other; the app names the next one with `await_previous_end`
  and the firmware goes on with it on the very next frame. Stretches come in a shuffled order, each layer on its own:
  every stretch plays before any comes round again, and never the same one twice in a row.
- **A tunnel hides the change of land:** an animation over everything, behind which the four layers are swapped.
- **The opening is one animation over everything,** the private car seen from your eyes as you walk, sit and turn.
  Your window is clear glass in it, so the land that is already rolling underneath shows through, and its last frame is clear
  all over.
- **Rain and snow begin and end gradually** without a jump: the weather file has a stop section for every few
  frames of its loop, and the app cuts to the one that begins on the frame showing.
- **Tonight's moon:** the four lands with a moon have a sky for each of eight phases; `src/moon.ts` works out
  tonight's from the bar's clock (in UTC, so the time zone does not matter), and the sky follows it as the nights go by.
- **The clock reads on a plain sky:** each land's sky has no stars in the corner where its clock goes.
- **Brightness** is one black, partly see-through layer over the picture, so the layers never show through each other.

`main.ts` only wires the parts together; each concern is a small module, every timer is a `createTimer()`, and the
rules are pure functions with tests.

| File | What it holds |
| --- | --- |
| `src/main.ts` | Wiring: the state, what each control does, when to draw |
| `src/input.ts` | What a control means: travel, whistle, weather, leave; a held press counts once |
| `src/ride.ts` | The journey from land to land: the tunnel, the next tunnel, the land beginning afresh |
| `src/scenery.ts` | The sky and the three layers of a land: names each layer's next stretch when it is due |
| `src/journey.ts` | The timetable: which stretch each layer plays next, and when to name it |
| `src/showers.ts` | When it rains: what OK chose (until the app is left), the setting, chance, and showers that come and go |
| `src/weatherControl.ts` | Rain and snow as the app runs them: begun and ended gently, or at once |
| `src/weather.ts` | Which weather section plays, and which stop section matches the frame showing |
| `src/events.ts` | The things that play once: the opening, another train, a shooting star, steam, the tunnel, the sign |
| `src/ambience.ts` | The other train and the shooting stars, now and then |
| `src/hints.ts` | The tips of the first launch, one control each, over the moving scenery |
| `src/buttons.ts` | The pictures of the buttons on the tips, the shapes all the apps share |
| `src/settings.ts`, `src/config.ts` | Reading the settings while the app runs; what each one means |
| `src/views.ts` | The elements on the two displays |
| `src/words.ts` | The back display's words |
| `src/screen.ts` | One draw request in flight, only changed elements sent; a request refused while a BUSY or custom timer holds the displays (firmware 1.5.1) is retried quietly, and the newest frame goes whole once the bar takes it |
| `src/timer.ts` | `createTimer()`: a timer that forgets itself when it fires, as the BUSY Bar needs |
| `src/chance.ts` | Chance seeded from the clock: the BUSY Bar's own `Math.random` starts the same at every launch |
| `src/moon.ts` | Tonight's moon: which of the eight drawings the sky shows |
| `src/store.ts` | The land to come back to, and whether the tips were seen |
| `src/throttle.ts` | Saving at once, then at most every 2 s, so a land is never lost when the app is closed from outside |
| `src/sound.ts` | The whistle, and the rails played again and again |
| `src/art.ts`, `src/lengths.ts` | Written by the tools: the lands and their stretches, the sounds' lengths |

## The art and the sounds

Every animation is drawn pixel by pixel by `tools/make_art.py` and the modules in `tools/art/` (`draw.py` the
drawing tools, `lands/` one module per land, `boarding.py` the opening, `weather.py`, `events.py`, `pack.py`), then
packed with the BUSY Bar firmware's own encoder. The opening is the private car built in metres and seen through a
small ray caster from where your eyes are in each frame, so the booth, the lamps and the cup keep their places as you
move; the coffee's steam is drawn over it. The whistle and the rails are computed from sine waves and noise by
`tools/make_sounds.py`; the whistle swells gently and is kept soft (-21 dB at its loudest). `tools/make_icon.py`
draws the two icons, a small steam engine, to BUSY's icon rules. The four night lands are drawn dark and their files
lift the dark colours (`NIGHT_TONE` in `draw.py`: black stays black and the lights stay as they are), so their details
read on the LEDs. All of it is deterministic: the same commands give the same files.

```sh
BUSY_FIRMWARE_SCRIPTS=<busybar-firmware/scripts> python3 tools/make_art.py --sheets <folder for preview pictures>
python3 tools/make_sounds.py
python3 tools/make_icon.py src/appmeta
```

Pillow is needed for the art and the icons. `make_art.py --tone 1.5` lifts every dark colour (`0.7` darkens), for
tuning to a real BUSY Bar's LEDs. `tools/check_timing.py` compares emulator screenshots with the picture the timetable
says should be showing, pixel for pixel (its header says how).

## Build and test

The app builds on Node 24 (`.nvmrc`). With a BUSY Bar connected or the
[BUSY Bar Emulator](https://github.com/busy-app/busybar-emulator) running:

```sh
npm install
npm run typecheck
npm test              # 95 unit tests on Node alone, no BUSY Bar: timetable, scenery, weather, showers, events, input, tips, saving, screen, settings, views, words, sounds, moon, one land per tunnel, the opening
npm run build         # dist/io.github.deepshift-dev.train.tgz
npm run app:install
npm run app:run
```

Emulator-tested on firmware 1.5.1 and 1.4.1.

Letter widths are measured from the BUSY Bar's built-in fonts (SIL Open Font License 1.1, based on Ark Pixel Font,
© 2021 TakWolf, © 2024-2026 Flipper FZCO).

## Support

Questions, bugs and ideas are welcome: open an issue in this repository on GitHub
(https://github.com/DeepShift-Dev/busybar-night-train/issues).

## Licence

MIT, see [LICENSE](LICENSE).
