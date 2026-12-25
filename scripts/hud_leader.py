"""Write the leader sequences of a leader.dtsi into the live HUD's definitions.

usage: hud_leader.py <leader.dtsi> <hud.definitions.json>

Each `ZMK_LEADER_SEQUENCE(name, bindings, KEYS)  // legend` becomes [[KEYS...], "legend"].
"""

import json
import re
import sys

SEQUENCE = re.compile(r"^ZMK_LEADER_SEQUENCE\((\w+),.*,\s*([A-Z0-9_ ]+?)\s*\)\s*(?://\s*(.*\S))?\s*$")


def sequences(text):
    found = []
    for line in text.splitlines():
        if not line.startswith("ZMK_LEADER_SEQUENCE("):
            continue
        match = SEQUENCE.match(line)
        if not match or not match[3]:
            sys.exit(f"hud_leader: no legend comment, or not one line: {line}")
        found.append([match[2].split(), match[3]])
    return found


def main():
    source, target = sys.argv[1:]
    with open(source, encoding="utf-8") as file:
        leader = sequences(file.read())
    with open(target, encoding="utf-8") as file:
        definitions = json.load(file)
    definitions["leader"] = leader
    with open(target, "w", encoding="utf-8") as file:
        json.dump(definitions, file, ensure_ascii=False, indent=1)
        file.write("\n")


main()
