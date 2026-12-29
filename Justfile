default:
    @just --list --unsorted

config := absolute_path('config')
build := absolute_path('.build')
out := absolute_path('firmware')
draw := absolute_path('draw')

export build_matrix := "build.yaml"

# Build firmware for matching targets.
[positional-arguments]
build expr *west_args: _check_yq_version
    #!/usr/bin/env bash
    set -euo pipefail
    python3 scripts/build_matrix.py build "$@"

# clear build cache and artifacts
clean:
    rm -rf {{ build }} {{ out }}

# clear all automatically generated files
clean-all: clean
    rm -rf .west zmk

# clear nix cache
clean-nix:
    nix-collect-garbage --delete-old

# Run every test: the scripts, facts written twice, and typing on the simulated keyboard.
check: type
    python3 -B -m unittest discover -s tests

# Type the test cases on the simulated keyboard, or only those with WORDS in their name.
type *words:
    python3 -B tests/keymap/run.py {{ words }}

# Parse and draw every layer using the Urchin module's physical geometry.
draw:
    #!/usr/bin/env bash
    set -euo pipefail
    keymap -c "{{ draw }}/config.yaml" parse -z "{{ config }}/base.keymap" >"{{ draw }}/base.yaml"
    keymap -c "{{ draw }}/config.yaml" draw "{{ draw }}/base.yaml" -d "modules/boards/urchin/boards/shields/urchin/urchin-layouts.dtsi" >"{{ draw }}/base.svg"

# Write what the live HUD draws (draw/hud.definitions.json) from the keymap.
hud: _check_yq_version
    #!/usr/bin/env bash
    set -euo pipefail
    keymap -c "{{ draw }}/config.yaml" parse -z "{{ config }}/base.keymap" |
        yq -y '.layout = {dts_layout: "modules/boards/urchin/boards/shields/urchin/urchin-layouts.dtsi"}' |
        python3 scripts/hud_games.py "{{ draw }}/games.yaml" >"{{ draw }}/hud-keymap.yaml"
    ZMKHUD_CONFIG="{{ draw }}/hud.yaml" nix run .#zmk-layer-hud -- import
    python3 scripts/hud_leader.py "{{ config }}/leader.dtsi" "{{ draw }}/hud.definitions.json"

# initialize west
init:
    west init -l config
    west update --fetch-opt=--filter=blob:none
    west zephyr-export

# List build targets.
list: _check_yq_version
    @python3 scripts/build_matrix.py list

# update west
update:
    west update --fetch-opt=--filter=blob:none

# upgrade zephyr-sdk and python dependencies
upgrade-sdk:
    nix flake update --flake .

# warn user if they are using golang-yq and not python-yq
[no-exit-message]
_check_yq_version:
    #!/usr/bin/env bash
    if yq --help 2>&1 | grep -qi 'eval'; then
        echo "This script requires python-yq, but PATH contains golang-yq" >&2
        echo "Please install python-yq or use the included nix shell" >&2
        exit 1
    fi

[no-cd]
test $testpath *FLAGS:
    #!/usr/bin/env bash
    set -euo pipefail
    testcase=$(basename "$testpath")
    build_dir="{{ build / "tests" / '$testcase' }}"
    config_dir="{{ '$(pwd)' / '$testpath' }}"
    cd {{ justfile_directory() }}

    if [[ "{{ FLAGS }}" != *"--no-build"* ]]; then
        echo "Running $testcase..."
        rm -rf "$build_dir"
        west build -s zmk/app -d "$build_dir" -b native_sim/native/64 -- \
            -DCONFIG_ASSERT=y -DZMK_CONFIG="$config_dir"
    fi

    ${build_dir}/zephyr/zmk.exe | sed -e "s/.*> //" |
        tee ${build_dir}/keycode_events.full.log |
        sed -n -f ${config_dir}/events.patterns > ${build_dir}/keycode_events.log
    if [[ "{{ FLAGS }}" == *"--verbose"* ]]; then
        cat ${build_dir}/keycode_events.log
    fi

    if [[ "{{ FLAGS }}" == *"--auto-accept"* ]]; then
        cp ${build_dir}/keycode_events.log ${config_dir}/keycode_events.snapshot
    fi
    diff -auZ ${config_dir}/keycode_events.snapshot ${build_dir}/keycode_events.log
