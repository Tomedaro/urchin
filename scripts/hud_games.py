"""Print what the keys do in the games under their legends, for the live HUD.

usage: hud_games.py <games.yaml> < keymap.yaml > keymap.yaml

games.yaml has {layer: {legend: action}}. The action becomes the key's hold legend.
"""

import sys

import yaml


def label(layers, games):
    for layer, actions in games.items():
        if layer not in layers:
            sys.exit(f"hud_games: no layer {layer}")
        actions = {str(legend): action for legend, action in actions.items()}
        found = set()
        keys = layers[layer]
        for i, key in enumerate(keys):
            legend = str(key.get("t", "") if isinstance(key, dict) else key)
            if legend in actions:
                keys[i] = {**(key if isinstance(key, dict) else {}), "t": legend, "h": actions[legend]}
                found.add(legend)
        if missing := sorted(actions.keys() - found):
            sys.exit(f"hud_games: {layer} has no key {', '.join(missing)}")


def main():
    keymap = yaml.safe_load(sys.stdin)
    with open(sys.argv[1], encoding="utf-8") as file:
        label(keymap["layers"], yaml.safe_load(file))
    yaml.safe_dump(keymap, sys.stdout, sort_keys=False, allow_unicode=True)


main()
