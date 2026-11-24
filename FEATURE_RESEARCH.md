# ZMK feature research

Research snapshot: 2026-11-04. This is a list of candidates, not a claim that they have been tested or adopted. The target is the display-less 34-key Urchin configuration in this repository, pinned to ZMK `0331b7d` and Zephyr `58a5874` (4.1). Preserve the current layout and known-good firmware when experimenting.

## Current capabilities

The keymap already has two typing layouts, navigation, function, number, system, mouse and game layers; home-row modifiers; combos; leader sequences; Unicode; adaptive repeat; smart number and mouse behaviors; an Alt-Tab swapper; and mouse movement and scrolling. It pins urob's adaptive-key, auto-layer, helpers, leader-key, tri-state and Unicode modules. Module presence does not imply every feature is bound.

## Candidates

### Combo tap-dance — no PR or module needed

Native ZMK can bind a tap-dance behavior to a combo. [PR #1518](https://github.com/zmkfirmware/zmk/pull/1518) merged this support in 2022 and is an ancestor of the pinned revision. The checked-out ZMK tree contains `app/tests/tap-dance/6-combo-tap2` as an upstream example.

This repository already defines `game_map_inv` in `config/base.keymap`: one activation emits M, two emit I. `config/combos.dtsi` contains a commented-out game-only Z+X example. It is not enabled. Another unbound `copy_cut` dance gives copy on one tap and cut on two.

The combo term controls how closely each chord's keys are pressed; the tap-dance term controls the interval for another activation. A single action normally waits for the dance to resolve. Test rapid repeated chords, interruption by typing, overlapping combos, prior-idle gating, release order and split operation. [Issue #1701](https://github.com/zmkfirmware/zmk/issues/1701) reports a separate unresolved output-order problem when a combo occurs while a tap-dance is pending. Suitable first experiments are noncritical game or media actions, not movement keys or frequent typing combos. See [ZMK tap-dance documentation](https://zmk.dev/docs/keymaps/behaviors/tap-dance).

### Adaptive keys and dead keys

The existing [adaptive-key module](https://github.com/urob/zmk-adaptive-key) chooses behavior based on a previous keycode, optional timing and modifiers, and supports dead keys and sequences. Magic Shift already uses it for repeat. Potential additions include a narrowly scoped accent prefix, punctuation pair, or context-dependent shortcut. Such rules may surprise users in programming, shortcuts or mixed-language text; test those cases and avoid broad changes to ordinary letters without a deliberate layout choice.

### Text editing and selection

An optional select-word/select-line workflow could select a word or line, then extend or shrink the selection on further presses. [bmijanovich's ZMK config](https://github.com/bmijanovich/zmk-config#word--line-selection) documents a macro/layer-based implementation with Mac and PC variants; it is another complete keymap, not a drop-in module. Adapt and test host-specific shortcuts, repeated selection, holds and cancellation before adopting. Simpler fixed shortcuts may be sufficient.

### Leader commands and Unicode

The existing leader module can invoke more symbols, shortcuts, macros or Unicode mode selections. `CONFIG_ZMK_LEADER_MAX_SEQUENCES=35` matches the current 35 sequences; increasing the number requires increasing that limit and checking prefixes for conflicts.

The pinned Unicode module's default is `UC_MODE_WIN_COMPOSE`; this config has no active override or mode-selection bindings. If the intended host is Linux, evaluate a Linux default or explicit runtime selection. Each host must support its selected input method; test German and Greek in real applications. See [zmk-unicode configuration](https://github.com/urob/zmk-unicode#configuration).

### Mouse controls

`config/mouse.dtsi` already configures acceleration and Nav/Fn layer-specific warp/precision scaling for movement and scrolling. Test the activation and tune these rather than duplicating them. [zmk-mouse-gesture](https://github.com/kot149/zmk-mouse-gesture) offers gesture recognition but documents an input source/listener; its compatibility and usefulness for this keyboard's input setup are unverified.

### Experimental sentence case

[rafaelromao/zmk-sentence-case](https://github.com/rafaelromao/zmk-sentence-case) documents a sentence-aware space and one-shot capitalization. It was created 2026-10-23; maturity and compatibility with the pinned stack have not been established. It tracks emitted key events, not editor text or cursor state. Integrating it would affect the Space/Nav hold-tap and Shift+Space dot-space behavior, and must be tested with Magic Shift, shortcuts, punctuation, Unicode, leader sequences and layers in an isolated experiment. The README describes tests; none were run for this assessment.

## Upstream PRs and issues

| Item | State on 2026-11-04 | Assessment |
| --- | --- | --- |
| [#1518: combo-triggered tap-dance](https://github.com/zmkfirmware/zmk/pull/1518) | Merged; ancestor of current ZMK pin | Already available; do not import again. |
| [#3514: reschedule combo timeout](https://github.com/zmkfirmware/zmk/pull/3514) | Open, unmerged | Investigate the [reported overlapping-combo timer issue #3513](https://github.com/zmkfirmware/zmk/issues/3513). The current source uses `k_work_schedule` and this keymap has overlapping 18/30 ms combos; that does not prove the issue occurs here. Reproduce before considering an isolated patch and test all combo/HRM interactions. |
| [#1380: leader key](https://github.com/zmkfirmware/zmk/pull/1380) | Open | Existing `zmk-leader-key` module already provides leader sequences; do not replace it blindly. |
| [#3373: tri-state behavior](https://github.com/zmkfirmware/zmk/pull/3373) | Open | Existing tri-state module supplies swapper and smart mouse; compare semantics before any future replacement. |
| [#1451: smart layers and Caps Word enhancements](https://github.com/zmkfirmware/zmk/pull/1451) | Closed, unmerged | Auto-layer is supplied by the installed module. Modifier-to-cancel Caps Word was not provided by the removed ineffective config override. |
| [#544: tap-only combos](https://github.com/zmkfirmware/zmk/issues/544) | Open issue | The existing hold-tap combo workaround is not equivalent to a proven native replacement; preserve it unless a replacement is tested. |

## Suggested order

1. Verify Unicode on the intended host and choose default/mode switching deliberately.
2. Experiment with one noncritical native combo tap-dance and test timing, ordering and overlap on both halves.
3. Reproduce or rule out #3513 on the real overlapping combos before considering #3514.
4. Choose one specific editing, adaptive-key or leader action based on actual use.
5. Evaluate sentence case separately; keep a working UF2 pair for rollback.

Build success alone does not prove typing timing, wireless behavior, host Unicode support or equivalence to another implementation. No features, patches or modules from this research were adopted during the assessment.
