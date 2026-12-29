# Urchin ZMK configuration

This repository is the configuration and local workspace for a wireless, 34-key split Urchin with nice!nano controllers. It builds `urchin_left` and `urchin_right` without a nice!view display. The actual keymap is [`config/urchin.keymap`](config/urchin.keymap), which selects the 34-key labels and includes [`config/base.keymap`](config/base.keymap); combos and leader sequences live in [`config/combos.dtsi`](config/combos.dtsi) and [`config/leader.dtsi`](config/leader.dtsi).

This configuration derives from [urob/zmk-config](https://github.com/urob/zmk-config). For the original author's detailed explanations of [timeless home-row mods](https://github.com/urob/zmk-config#timeless-homerow-mods), [combos](https://github.com/urob/zmk-config#using-combos-instead-of-a-symbol-layer), and [smart layers and other behaviors](https://github.com/urob/zmk-config#smart-layers-and-other-gimmicks), see the upstream documentation. Those explanations describe upstream's layout; use this repository's keymap as the authority for current bindings.

## Layout and modes

The base has three rows of five keys and two thumbs per half. The B2 layout
reconstructs the design in the downloaded reference; its behavior must be
tested on the keyboard before relying on it.

| Layer | Purpose |
|---|---|
| Base / Qwerty | Colemak-style or QWERTY typing with home-row mods. |
| French and accent layers | Optional Colemak overlay for EurKEY accents and glyphs. |
| Cyrillic / Second | Ukrainian and Russian letters by the sound of the Colemak keys, and their relatives. See [Cyrillic](#cyrillic). |
| Mouse | Mouse movement, scrolling and buttons; Leader, then `M`. |
| NumWord | Automatic number entry; Leader, then `N`. |
| Fn / FnRight | Equivalent Extend maps reached by holding either inner thumb. FnCyr, FnRightCyr and NumCyr are the same maps while typing Cyrillic. |
| Num | Hold `Z` for mirrored number pads and operators. |
| Workspace | Hold `Z` and the left inner thumb for Super+digits. |
| Sys | Hold both inner thumbs for Bluetooth, media and maintenance. |
| Fps, Rpg, Factorio | Three game profiles, each with a layer of numbers: Weapons, More and Build. See [Games](#games). |
| Type | Base's keys inside a game. |

On typing layers, the left outer thumb is Space/Ctrl, the left inner thumb
Tab/Extend, the right inner thumb Enter/Extend, and the right outer thumb
Magic Shift/Shift. Shift+Space invokes sentence punctuation. Hold-tap timing
and same-hand rolls need physical testing.

Combos put actions on the left hand, so that they work with the right one on a
mouse, and punctuation on the right. Shift gives a symbol's sibling: `-` and
`_`, `–` and `—`, `(` and `<`, Backspace and Delete. With Ctrl, Alt or Super
held, the comma and dot keys send themselves, so shortcuts such as
Ctrl+Shift+`.` arrive whole. The guillemets, dashes, ellipsis and Leader's
German and Greek letters need EurKEY (`eu`) on the host.

Hold both inner thumbs for Sys; release either to leave. Num gives the right
inner thumb a decimal binding, so leave Num or Mouse before entering Sys.
Maintenance actions require an 800 ms hold with Sys active. Cancellation on
release is based on delivered key and layer events; behavior at the timing
boundary has not been validated on the wireless split. Do not use reset,
Bluetooth clear or bootloader casually.

French mode uses EurKEY (`eu`) on the host and is intended for the Base
Colemak layout. Hold either inner thumb for Extend, tap the physical `G`
position, then release the thumb to toggle French mode. For example, hold the
physical `T` position and tap `E` for é;
hold `F` and tap `E` for ê. Accent holds resolve when another key is pressed,
which makes fast same-hand rolls more likely to trigger accents.

On Extend, the physical `B` position switches between English and Cyrillic, and
`V` sends F14 for the host to bind; Linux names it `XF86Launch5`. `W`+`F`+`P` sends Alt+Enter,
the host's fullscreen toggle. Super+number workspace actions and desktop
shortcuts also depend on host bindings.
See the keymap source for all bindings and combo layer scopes.

## Games

Three profiles for the left hand, with the right one on the mouse, in [`config/games.dtsi`](config/games.dtsi). Three fingers of the right hand switch: `L`+`U`+`Y` Fps, `N`+`E`+`I` Rpg, `H`+`,`+`.` Factorio. The same keys return to the typing layer in use; another row's go straight to that profile.

`W A S D` sit one column to the right of a typist's, so that the pinky has Shift. The eight keys around them work alike in every profile:

| Press | `Q` | `E` | `R` | `F` | `V` | `C` | `X` | `Z` |
|---|---|---|---|---|---|---|---|---|
| Alone | `Q` | `E` | `R` | `F` | `V` | `C` | `X` | `Z` |
| With More, but for Factorio | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |

Two neighbours pressed together give the letter between them: `E`+`R` H, `R`+`F` T, `F`+`V` G, `V`+`C` B, `C`+`X` M, `X`+`Z` I. With one key left out: `Q`+`E` Esc, `Z`+`C` Enter, `X`+`V` F5 in Rpg and P in Factorio.

- **More** is the left inner thumb, held, or tapped before one key. Tapped again it still waits for that key. With it the right hand has F1 to F12, and Ctrl is Alt.
- **Fps** has Shift on that thumb, for a dash, and its numbers under the pinky at home. `G` is on the `Z` key and `Z` between `F` and `V`. `Q` and `E` are in no pair, so that they never wait. With the pinky, Tab is Esc.
- **Rpg**: press `W` twice and hold it to run (Shift+`W`).
- **Factorio**: More has the number pad of Num, 1 to 9 under three fingers and 0 on Space, as building needs no steering. The inner column, `B` `G` `V` on Base, has Alt+`D`, Alt+`U` and Alt+`B` to deconstruct, upgrade and make a blueprint. Tab is Ctrl+`Y`, redo.
- **Type**, the right inner thumb, brings Base's keys for a name or a search. Enter or Esc sends or cancels and returns to the game. Pressed twice, the thumb leaves the games.

`W A S D`, Space, Shift, Ctrl and Tab are in no combo and wait for nothing; a key that is in a pair waits up to 30 ms. The live HUD prints what the keys do in Doom Eternal, The Witcher 3 and Factorio, from [`draw/games.yaml`](draw/games.yaml).

## Cyrillic

One set of letters for Ukrainian and Russian, in [`config/cyrillic.dtsi`](config/cyrillic.dtsi). The computer stays on the standard Ukrainian layout and the firmware holds the arrangement, so other keyboards on the same computer are unaffected:

```text
Ь Ш З П Б   Й Л У І Я
А Р С Т Г   М Н Е И О
Ы Х Ч Д В   К Ж , . ?
```

`G`+`V`, then a letter, gives its relative: `Ь`→`Ъ`, `Ш`→`Щ`, `Й`→`'`, `У`→`Ю`, `І`→`Ї`, `А`→`Э`, `Г`→`Ґ`, `Е`→`Є`, `О`→`Ё`, `Ч`→`Ц`, `В`→`Ф`. Punctuation and the symbol combos stay where they are in English. With Ctrl, Alt or Super held the keys are the English ones, so Ctrl+`C` still copies. Leader is English only, and turning a game profile on returns to English.

Hold either inner thumb and tap `B` to switch. The keyboard changes its letters and tells the computer which layout they need: **F13 selects Ukrainian, F15 English**. As each key names a layout, switching once more always brings the two back together. Standard Ukrainian has no `@`, `#`, `^`, `&` or backtick; for those the firmware selects English, types the symbol and selects Ukrainian again.

The computer has to act on F13 and F15 before the next key arrives. On Linux an XKB option does; the NixOS configuration has it as `urchin:layout` (`modules/desktop/hyprland/keyboard.nix`). `ы`, `э`, `ъ` and `ё` need the AltGr layer of Linux's Ukrainian layout. Windows' has none of them, and macOS has `ё` on another key.

## Setup and local builds

Install [Nix with flakes](https://nixos.org/download/) and optionally [direnv](https://direnv.net/) with its shell hook. From a clone of this repository, run `direnv allow` to enter its pinned development shell, or use `nix develop`. Then initialize dependencies once:

```sh
just init                 # west init -l config, west update, west zephyr-export
just list                 # board, shield, snippet and artifact name
just build all            # all targets in build.yaml
just build urchin_left    # case-insensitive target expression
just build all -p         # pass pristine build option to west
just check                # every test, see below
just type enter           # only the typing cases with "enter" in their name
```

[`build.yaml`](build.yaml) defines `nice_nano//zmk` targets for `urchin_left`, `urchin_right`, and `settings_reset`. Successful builds put their UF2 artifacts in `firmware/`: `urchin_left.uf2`, `urchin_right.uf2`, and `settings_reset.uf2`. `firmware/` and `.build/` are ignored local output; `just clean` removes both. Back up any firmware you want to keep before cleaning or rebuilding.

## Tests

`just check` runs what GitHub runs, in about 20 seconds after `just init`:

- **Typing** ([`tests/keymap`](tests/keymap)): `config/base.keymap` is built for ZMK's simulator, which presses the keys of every case. The result is compared as text, as a computer with EurKEY and Ukrainian would see it. A case is a line in `english.py`, `cyrillic.py` or `games.py`; the keys go by what Base types on them.
- **Facts written twice** ([`tests/test_consistency.py`](tests/test_consistency.py)): layer numbers against the layers, the HUD's timings against the keymap's, English and Cyrillic combos, pinned revisions.
- **Scripts**: the build matrix.

The simulator has no radio, no second half and no real fingers: timing, Bluetooth and the guarded keys on Sys still need trying on the keyboard. A change that should not alter the firmware can be proven so: build before and after, and `cmp` the UF2 files.

## Back up and flash

1. Save known-working left and right UF2 files outside `firmware/` before replacing them. UF2 files are build artifacts, not a backup of the keyboard's saved Bluetooth settings.
2. Build the new left and right artifacts, or download matching artifacts from the repository's build workflow. Do not interchange the halves.
3. Put the left controller into its bootloader (normally double-press its reset button), then copy `urchin_left.uf2` to the mounted USB drive. The drive ejects/reboots after flashing. Repeat on the right controller with `urchin_right.uf2`. See [ZMK's flashing guide](https://zmk.dev/docs/user-setup#flash-the-firmware) for bootloader details.
4. Reconnect and check both halves. If rolling back, flash the matching saved left and right UF2 files the same way.

**Settings reset is destructive:** `settings_reset.uf2` clears the controller's stored settings, including Bluetooth bonds. It is a recovery tool, not the normal firmware update. Use it only when needed, on each affected half, then flash the correct normal half firmware again and re-pair devices as needed. See [ZMK's settings-reset guidance](https://zmk.dev/docs/troubleshooting/connection-issues#split-keyboard-halves-unable-to-pair).

## Drawing

`just draw` uses [keymap-drawer](https://github.com/caksoylar/keymap-drawer) to parse `config/base.keymap` with `draw/config.yaml` (which supplies the same 34-key labels and wireless define as the entrypoint), then draws all parsed layers to `draw/base.svg`. Combos are shown as separate mini-keyboards to avoid overlapping labels; their actual active layers are defined in `config/combos.dtsi`. The drawing uses the pinned Urchin module's `modules/boards/urchin/boards/shields/urchin/urchin-layouts.dtsi` physical layout, rather than a Ferris/Sweep approximation. Run `just init` first so that the module is available.

From the repository root, generate and open the drawing with:

```sh
nix develop --command just draw
xdg-open draw/base.svg
```

`svg` is a file format, not a command. `xdg-open` uses the desktop's configured SVG viewer; a web browser can also open the file directly. The older `draw/keymap.png` is not regenerated by this recipe.

## Live layer HUD

[zmk-layer-hud](https://github.com/rafaelromao/zmk-layer-hud) shows the active layer on screen under Hyprland and lights the keys as they are pressed. The left half reports layers and key positions through the `layer_signal` node in [`config/urchin.keymap`](config/urchin.keymap), over Bluetooth, or over USB through the `layer-hud-usb-uart` snippet in `build.yaml`. The right half needs no change for it.

```sh
nix develop --command just hud    # after a keymap change: write draw/hud.definitions.json
```

The NixOS configuration runs the HUD hidden from login (`urchin-hud.service`), reading [`draw/hud.yaml`](draw/hud.yaml) from `~/Projects/urchin`; a running HUD picks up `just hud` by itself. Super+Alt+K shows or hides it and Super+Alt+Shift+K moves it to the other monitor. `zmk-layer-hud status`, `doctor` and `log` say what it is doing.

To run it without that configuration, or to try a change to the package, stop the service first:

```sh
systemctl --user stop urchin-hud
ZMKHUD_CONFIG=$PWD/draw/hud.yaml nix run .#zmk-layer-hud -- start
```

Besides the layer, it shows what no key legend says. Each combo sits between its keys, on the layers where it works and while the keys are large enough. After Leader, the board shows where each key leads until a sequence ends or another key cancels it. Shift held for a moment shows what it changes besides capitals. `guide:` in [`draw/hud.yaml`](draw/hud.yaml) has the names and timings; the leader's legends are the comments in [`config/leader.dtsi`](config/leader.dtsi).

Drag the HUD to move it. Dragged across the edge to the other monitor, it hops there; drag it again to place it. It opens on that monitor from then on, and on another one while that is unplugged.

Colours are in [`nix/zmk-layer-hud-theme.css`](nix/zmk-layer-hud-theme.css). Over USB, reading the signal needs the package's udev rule, through `services.udev.packages`. The upstream `setup`, `update` and `autostart` commands do not apply to the Nix package, and it does not write the `shortcuts:` keybinds, because Home Manager owns the Hyprland config.

The firmware module in `config/west.yml` and the package in [`nix/zmk-layer-hud.nix`](nix/zmk-layer-hud.nix) pin the same upstream revision. Change them together: they share a wire protocol.

## Dependency pinning

[`config/west.yml`](config/west.yml) pins ZMK, the Urchin board module, and other direct west projects to explicit revisions; ZMK's imported manifest supplies its remaining dependencies. [`flake.lock`](flake.lock) pins the Nix environment. `just update` checks out the revisions in the west manifest; it does not intentionally advance these pins. To upgrade, change the relevant manifest revisions deliberately, update the workspace, build both halves and the reset target, and verify them before adopting the new pins. `just upgrade-sdk` updates the Nix lock and should likewise be deliberate. Keep local module changes safe before updating.

See [feature research](FEATURE_RESEARCH.md) for unimplemented behavior and upstream PR candidates.
