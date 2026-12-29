"""Facts that are written in more than one file, and that no build compares."""

import re
import subprocess
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def defines(path):
    return {name: int(value) for name, value in re.findall(r"^#define (\w+) (\d+)\b", read(path), re.M)}


def combos(path):
    """{name: [keys, layers, term, idle, ...]}, as written."""
    found = {}
    for arguments in re.findall(r"^ZMK_COMBO\((.*)\)", read(path), re.M):
        name, *rest = [argument.strip() for argument in re.split(r",(?![^(]*\))", arguments)]
        found[name] = rest[1:]
    return found


class Consistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        command = ["keymap", "-c", "draw/config.yaml", "parse", "-z", "config/base.keymap"]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        cls.drawing = yaml.safe_load(result.stdout)

    def test_layer_numbers_follow_the_layers(self):
        """ZMK numbers layers by their order; a wrong #define compiles and reaches another layer."""
        numbered = re.findall(r"^#define \w+ (\d+) +// (\w+)$", read("config/base.keymap"), re.M)
        self.assertEqual([(str(i), name) for i, name in enumerate(self.drawing["layers"])], numbered)

    def test_hud_has_the_keymaps_timings(self):
        hud = yaml.safe_load(read("draw/hud.yaml"))
        timings = defines("config/combos.dtsi")
        self.assertEqual((timings["COMBO_TERM_SLOW"], timings["COMBO_IDLE_SLOW"]),
                         (hud["combo_term_ms"], hud["combo_idle_ms"]))
        _, _, term, idle, *_ = combos("config/combos.dtsi")["ldr"]
        hold = re.search(r"#define MAKE_HRM.*?tapping-term-ms = <(\d+)>", read("config/base.keymap"), re.S)
        leader = hud["guide"]["leader"]
        self.assertEqual((timings[term], timings[idle], int(hold[1])),
                         (leader["term_ms"], leader["idle_ms"], leader["hold_ms"]))

    def test_cyrillic_combos_are_where_the_english_ones_are(self):
        english = combos("config/combos.dtsi")
        twins = {name: combo for name, combo in combos("config/cyrillic.dtsi").items()
                 if name.removeprefix("cy_") in english}
        self.assertGreater(len(twins), 10)
        for name, (keys, _, term, idle, *_) in twins.items():
            with self.subTest(name):
                twin_keys, _, *twin_timing = english[name.removeprefix("cy_")]
                self.assertEqual((twin_keys, *twin_timing[:2]), (keys, term, idle))

    def test_cyrillic_letters_show_their_relatives(self):
        letters, relatives = self.drawing["layers"]["Cyrillic"], self.drawing["layers"]["Second"]
        shown = {i: letter.get("s") for i, letter in enumerate(letters) if isinstance(letter, dict)}
        # Keys without a relative are transparent, which is a dict.
        for i, relative in enumerate(relatives):
            if isinstance(relative, str):
                with self.subTest(relative):
                    self.assertEqual(relative, shown.get(i))

    def test_pinned_revisions_agree(self):
        projects = {project["name"]: project for project in yaml.safe_load(read("config/west.yml"))["manifest"]["projects"]}
        nix = re.search(r'\brev = "(\w+)"', read("nix/zmk-layer-hud.nix"))[1]
        self.assertEqual(projects["zmk-layer-hud"]["revision"], nix)
        workflow = re.search(r"zmkfirmware/zmk/.*@(\w+)", read(".github/workflows/build.yml"))[1]
        self.assertEqual(projects["zmk"]["revision"], workflow)


if __name__ == "__main__":
    unittest.main()
