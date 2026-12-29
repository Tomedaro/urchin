"""What a computer makes of the simulated keyboard's log: text, <shortcuts> and {LAYER on|off}.

The computer is the one the keymap is meant for: EurKEY first, Ukrainian fourth, and the
option in xkb/ by which F13 and F15 select them (readme.md, "Cyrillic").
"""

import re
from pathlib import Path

from xkbcommon import xkb

LAYOUTS = "eu,us,us,ua"
VARIANTS = ",colemak_dh_ortho,,"
OPTIONS = "caps:backspace,urchin:layout"
XKB_OPTION = Path(__file__).parent / "xkb"

LOG = re.compile(r"hid_listener_keycode_(?P<way>pressed|released): usage_page 0x07 keycode 0x(?P<usage>\w+)"
                 r"|Modifiers set to 0x(?P<modifiers>\w+)"
                 r"|layer_changed: layer (?P<layer>\d+) state (?P<state>[01])")

# HID usages from 0x04, by the kernel's name for the key: letters, digits, then the rest in order.
USAGES = dict(enumerate("""
    AC01 AB05 AB03 AC03 AD03 AC04 AC05 AC06 AD08 AC07 AC08 AC09 AB07
    AB06 AD09 AD10 AD01 AD04 AC02 AD05 AD07 AB04 AD02 AB02 AD06 AB01
    AE01 AE02 AE03 AE04 AE05 AE06 AE07 AE08 AE09 AE10
    RTRN ESC BKSP TAB SPCE AE11 AE12 AD11 AD12 BKSL - AC10 AC11 TLDE AB08 AB09 AB10 CAPS
    FK01 FK02 FK03 FK04 FK05 FK06 FK07 FK08 FK09 FK10 FK11 FK12
    PRSC SCLK PAUS INS HOME PGUP DELE END PGDN RGHT LEFT DOWN UP
""".split(), 0x04)) | {0x68: "FK13", 0x69: "FK14", 0x6A: "FK15"}
LAYOUT_KEYS = {0x68, 0x6A}  # F13 and F15.
MODIFIERS = "LCTL LFSH LALT LWIN RCTL RTSH RALT RWIN".split()  # By their bits.
# AltGr and Shift choose a character; with any other modifier it is a shortcut.
SHORTCUT = 0b10011101
PREFIXES = (("C-", 0b00010001), ("A-", 0b00000100), ("M-", 0b10001000), ("S-", 0b00100010))


class Computer:
    def __init__(self):
        context = xkb.Context(no_default_includes=True)
        context.include_path_append(str(XKB_OPTION))
        context.include_path_append_default()
        self.keymap = context.keymap_new_from_names("evdev", "pc105", LAYOUTS, VARIANTS, OPTIONS)
        self.state = self.keymap.state_new()
        self.compose = context.compose_table_new_from_locale("en_US.UTF-8").compose_state_new()
        self.modifiers = 0
        self.down = set()

    def set_modifiers(self, modifiers):
        for bit, name in enumerate(MODIFIERS):
            if (self.modifiers ^ modifiers) >> bit & 1:
                way = xkb.XKB_KEY_DOWN if modifiers >> bit & 1 else xkb.XKB_KEY_UP
                self.state.update_key(self.keymap.key_by_name(name), way)
        self.modifiers = modifiers

    def release(self, usage):
        self.down.discard(usage)

    def press(self, usage):
        if usage in self.down:
            return "{pressed twice}"
        self.down.add(usage)
        key = self.keymap.key_by_name(USAGES[usage])
        if usage in LAYOUT_KEYS:
            self.state.update_key(key, xkb.XKB_KEY_DOWN)
            self.state.update_key(key, xkb.XKB_KEY_UP)
            return ""
        symbol = self.state.key_get_one_sym(key)
        text = self.state.key_get_string(key)
        name = xkb.keysym_get_name(symbol)
        if self.modifiers & SHORTCUT:
            plain = xkb.keysym_to_string(self.keymap.key_get_syms_by_level(key, 0, 0)[0]) or ""
            return self.shortcut(plain if plain.isprintable() and plain else name, SHORTCUT | 0b00100010)
        self.compose.feed(symbol)
        status = self.compose.get_status()
        if status == xkb.lib.XKB_COMPOSE_COMPOSING:
            return ""
        if status == xkb.lib.XKB_COMPOSE_CANCELLED:
            self.compose.reset()
            return "{no such accent}"
        if status == xkb.lib.XKB_COMPOSE_COMPOSED:
            text = self.compose.get_utf8()
            self.compose.reset()
        return text if text and text.isprintable() else self.shortcut(name, 0b00100010)

    def shortcut(self, name, shown):
        held = self.modifiers & shown
        return "<" + "".join(prefix for prefix, bits in PREFIXES if held & bits) + name + ">"


def decode(log, layers):
    """The log as text, by `layers`, {number: name}, for the layers to report. Also the keys left down."""
    computer = Computer()
    typed = []
    changed = None  # The key comes in the log before the modifiers it is sent with.
    for line in log:
        match = LOG.search(line)
        if not match:
            continue
        if match["way"]:
            changed = match["way"], int(match["usage"], 16)
        elif match["layer"]:
            if name := layers.get(int(match["layer"])):
                typed.append(f"{{{name} {'on' if match['state'] == '1' else 'off'}}}")
        else:
            computer.set_modifiers(int(match["modifiers"], 16))
            if changed and changed[1] < 0xE0:
                if changed[0] == "pressed":
                    typed.append(computer.press(changed[1]))
                else:
                    computer.release(changed[1])
            changed = None
    return "".join(typed), computer.down
