#!/usr/bin/env python3
"""Types every case on the real keymap in ZMK's simulator, and compares what a computer gets.

usage: run.py [WORDS]    only cases with WORDS in their name

The keymap is built as it is, for ZMK's mock key matrix instead of the Urchin.
"""

import re
import subprocess
import sys
from pathlib import Path

import cyrillic
import english
import games
from decode import decode
from keys import devicetree

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
BUILD = ROOT / ".build" / "keymap-tests"
BOARD = "native_sim/native/zmk_test_mock"

KEYMAP = """\
#include "{root}/modules/zmk/helpers/include/zmk-helpers/key-labels/34.h"
#include "{root}/config/base.keymap"
#include <dt-bindings/zmk/kscan_mock.h>
&kscan {{
    rows = <4>;
    columns = <10>;
    events = <
{events}
    >;
}};
"""
# The rest of urchin.conf is about the radio and sleep, which the simulator has not.
SHARED_OPTIONS = re.compile(r"^CONFIG_ZMK_(?:POINTING|LEADER|COMBO|ADAPTIVE).*$", re.M)
LAYERS_SHOWN = {"FRENCH", "CYR", "FPS", "RPG", "FACT", "TYPE", "MOUSE"}


def build(cases):
    config = BUILD / "config"
    config.mkdir(parents=True, exist_ok=True)
    events = "\n".join(devicetree(case.events) for case in cases)
    (config / "native_sim.keymap").write_text(KEYMAP.format(root=ROOT, events=events))
    options = SHARED_OPTIONS.findall((CONFIG / "urchin.conf").read_text())
    (config / "native_sim.conf").write_text("\n".join([*options, "CONFIG_LOG=y", "CONFIG_ZMK_LOG_LEVEL_DBG=y", ""]))
    command = ["west", "build", "--pristine", "-s", "zmk/app", "-d", str(BUILD / "zmk"), "-b", BOARD, "--",
               "-DCONFIG_ASSERT=y", f"-DZMK_CONFIG={config}", f"-DZMK_EXTRA_MODULES={CONFIG}"]
    result = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        sys.exit(result.stdout + "\nThe keymap does not build for the simulator.")


def simulate():
    # --no-rt: as fast as it can, on its own clock.
    result = subprocess.run([BUILD / "zmk/zephyr/zmk.exe", "--no-rt"], text=True, errors="replace",
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    (BUILD / "log").write_text(result.stdout)
    return result.stdout.splitlines()


def layers_shown():
    numbers = re.findall(r"^#define (\w+) (\d+)\b", (CONFIG / "base.keymap").read_text(), re.M)
    return {int(number): name for name, number in numbers if name in LAYERS_SHOWN}


def main():
    words = " ".join(sys.argv[1:]).lower()
    cases = [case for suite in (english, cyrillic, games) for case in suite.cases() if words in case.name.lower()]
    if not cases:
        sys.exit(f"no case has {words!r} in its name")
    build(cases)
    typed, down = decode(simulate(), layers_shown())
    results = typed.split("jj")[1:]
    results += ["(did not get this far)"] * (len(cases) - len(results))
    wrong = [(case, result) for case, result in zip(cases, results) if result != case.types]
    for case, result in wrong:
        print(f"{case.name}\n  expected {case.types}\n  typed    {result}")
    if down:
        print("keys left down:", ", ".join(f"0x{usage:02x}" for usage in sorted(down)))
    if len(results) != len(cases):
        print(f"{len(results)} results for {len(cases)} cases")
    print(f"{len(cases) - len(wrong)} of {len(cases)} right")
    sys.exit(bool(wrong or down or len(results) != len(cases)))


if __name__ == "__main__":
    main()
