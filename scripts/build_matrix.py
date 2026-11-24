#!/usr/bin/env python3
"""List and build ZMK targets from a GitHub Actions-style build matrix."""

import itertools
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("board", "shield", "snippet", "artifact-name", "cmake-args")


def fail(message):
    raise ValueError(message)


def matrix_targets(path):
    # python-yq provides YAML decoding; JSON keeps field boundaries intact.
    result = subprocess.run(["yq", "-c", ".", path], text=True, capture_output=True)
    if result.returncode:
        fail(f"cannot parse matrix {path!r}: {result.stderr.strip()}")
    try:
        matrix = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        fail(f"cannot parse matrix {path!r}: {error}")
    if not isinstance(matrix, dict):
        fail("matrix must be a mapping")
    unknown = matrix.keys() - set(FIELDS) - {"include"}
    if unknown:
        fail(f"unknown matrix fields: {', '.join(sorted(unknown))}")

    axes = {key: value for key, value in matrix.items() if key != "include"}
    for key, values in axes.items():
        if not isinstance(values, list) or not values:
            fail(f"matrix field {key!r} must be a nonempty array")
        for value in values:
            validate_value(key, value)
    includes = matrix.get("include", [])
    if not isinstance(includes, list):
        fail("matrix include must be an array")
    for entry in includes:
        if not isinstance(entry, dict):
            fail("each matrix include entry must be a mapping")
        unknown = entry.keys() - set(FIELDS)
        if unknown:
            fail(f"unknown include fields: {', '.join(sorted(unknown))}")
        for key, value in entry.items():
            validate_value(key, value)

    originals = [dict(zip(axes, values)) for values in itertools.product(*axes.values())] if axes else []
    targets = [entry.copy() for entry in originals]
    # Include entries overlay combinations only when they do not replace an
    # original axis value; otherwise they create a new combination.
    for entry in includes:
        matched = False
        for original, target in zip(originals, targets):
            if all(key not in original or original[key] == value for key, value in entry.items()):
                target.update(entry)
                matched = True
        if not matched:
            targets.append(entry.copy())

    if not targets:
        fail("matrix must contain at least one target")

    for target in targets:
        if not target.get("board", "").strip():
            fail("every matrix target must specify a nonempty board")
        artifact = target.get("artifact-name") or (
            (target.get("shield", "").replace(" ", "+") + "-" if target.get("shield") else "")
            + target["board"].replace("/", "_")
        )
        if artifact in (".", "..") or "/" in artifact or "\\" in artifact:
            fail(f"invalid artifact name: {artifact!r}")
        target["_artifact"] = artifact
        try:
            target["_cmake"] = shlex.split(target.get("cmake-args", ""))
        except ValueError as error:
            fail(f"invalid cmake-args for {artifact!r}: {error}")
    return targets


def validate_value(key, value):
    if not isinstance(value, str) or "\0" in value or "\n" in value or "\r" in value:
        fail(f"matrix field {key!r} must be a single-line string")


def build_target(target, west_args):
    artifact = target["_artifact"]
    build_dir = ROOT / ".build" / artifact
    command = ["west", "build", "-s", "zmk/app", "-d", str(build_dir), "-b", target["board"]]
    command.extend(west_args)
    if target.get("snippet"):
        command.extend(["-S", target["snippet"]])
    command.extend(["--", f"-DZMK_CONFIG={ROOT / 'config'}"])
    if target.get("shield"):
        command.append(f"-DSHIELD={target['shield']}")
    command.extend(target["_cmake"])
    print(f"Building firmware for {artifact}...", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)
    uf2 = build_dir / "zephyr" / "zmk.uf2"
    source = uf2 if uf2.is_file() else build_dir / "zephyr" / "zmk.bin"
    out = ROOT / "firmware"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out / (artifact + source.suffix))


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "build"):
        fail("usage: build_matrix.py list | build EXPR [WEST_ARGS ...]")
    mode = sys.argv[1]
    if (mode == "list" and len(sys.argv) != 2) or (mode == "build" and len(sys.argv) < 3):
        fail("usage: build_matrix.py list | build EXPR [WEST_ARGS ...]")
    targets = matrix_targets(os.environ.get("build_matrix", "build.yaml"))
    if mode == "list":
        for target in sorted(targets, key=lambda item: tuple(item.get(key, "") for key in FIELDS)):
            print("\t".join(target.get(key, "") for key in FIELDS[:-1]).rstrip("\t"))
        return
    expression = sys.argv[2]
    try:
        pattern = re.compile(expression, re.IGNORECASE) if expression != "all" else None
    except re.error as error:
        fail(f"invalid target expression: {error}")
    selected = [target for target in targets if pattern is None or pattern.search(",".join(target.get(key, "") for key in FIELDS))]
    if not selected:
        fail("No matching targets found. Aborting...")
    for target in selected:
        build_target(target, sys.argv[3:])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"build matrix: {error}", file=sys.stderr)
        sys.exit(error.returncode if isinstance(error, subprocess.CalledProcessError) and error.returncode > 0 else 1)
