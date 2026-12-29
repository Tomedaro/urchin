# The on-screen layer HUD (host side). Keep `version` and `rev` in step with the
# zmk-layer-hud revision in config/west.yml: both halves speak the same protocol.
{ lib
, stdenvNoCC
, fetchFromGitHub
, python3
, keymap-drawer
, wrapGAppsHook3
, gobject-introspection
, gtk3
, webkitgtk_4_1
, gtk-layer-shell
, mesa
, nodejs
, bash
, coreutils
, git
, dbus
, procps
}:
let
  # The panel (GTK bindings) and the feed share one interpreter.
  pythonEnv = python3.withPackages (ps: [
    (ps.toPythonModule keymap-drawer)
    ps.bleak
    ps.jeepney
    ps.dbus-fast
    ps.pycairo
    ps.pygobject3
    ps.pyserial
    ps.pyyaml
    ps.websockets
  ]);
in
stdenvNoCC.mkDerivation rec {
  pname = "zmk-layer-hud";
  version = "1.2.0";

  src = fetchFromGitHub {
    owner = "rafaelromao";
    repo = pname;
    rev = "ddf52fb44a29fd7de2b260a465604c016b934458"; # v1.2.0
    hash = "sha256-7WjFXuw7KAi6nVSzFGHQpb8FdFIw+yVwxTSKCsRPzs4=";
  };

  nativeBuildInputs = [ wrapGAppsHook3 gobject-introspection ];
  buildInputs = [ gtk3 webkitgtk_4_1 gtk-layer-shell ];
  nativeCheckInputs = [ pythonEnv dbus git nodejs procps ];

  patches = [
    # Upstream scans for the keyboard, which a connected one does not answer, and
    # its bleak session ends by disconnecting the keyboard from the whole system.
    ./zmk-layer-hud-bluez.patch
    # Columns past the monitor's edge would place the HUD off-screen.
    ./zmk-layer-hud-position.patch
    # Drag the HUD to another monitor, or `zmk-layer-hud screen`; upstream always
    # takes the external one.
    ./zmk-layer-hud-screen.patch
    # The stats beside the keys grow with a HUD resized larger; upstream's stay 188px.
    ./zmk-layer-hud-side.patch
    # Combos between their keys, a waiting leader's choices, and what Shift changes.
    ./zmk-layer-hud-guide.patch
    # Games: a held Shift is not looked up on layers in `no_shift`, and a layer left undrawn
    # (the moment a second W would run) does not flicker in the banner.
    ./zmk-layer-hud-games.patch
    # Upstream drops the counts of any second in which more was deleted than typed.
    ./zmk-layer-hud-tally.patch
  ];

  # `start` appends keybinds to ~/.config/hypr/hyprland.lua, which Home Manager
  # keeps read-only; bind `zmk-layer-hud toggle` in the Hyprland config instead.
  postPatch = ''
    substituteInPlace host/linux/hud.sh \
      --replace-fail '"$FEED_PYTHON" "$ROOT/host/shortcuts.py"' ""
    cat ${./zmk-layer-hud-theme.css} >> hud/hud.css
  '';

  dontBuild = true;
  dontWrapGApps = true;

  doCheck = true;
  checkPhase = ''
    runHook preCheck
    HOME=$TMPDIR python3 -m unittest discover -s host -p '*_test.py'
    # Not words_test.js, which does not end, without the patches either.
    for page in guide hud keystrokes play stats strip; do
      node hud/tests/''${page}_test.js
    done
    runHook postCheck
  '';

  installPhase = ''
    runHook preInstall
    root=$out/share/zmk-layer-hud
    mkdir -p $root $out/bin
    cp -r bin config host hud version.txt $root/
    install -Dm644 -t $out/lib/udev/rules.d contrib/udev/60-zmk-layer-hud.rules

    # The command line runs its verbs under the virtualenv `setup` would build.
    mkdir -p $root/.venv/bin
    ln -s ${pythonEnv}/bin/python3 $root/.venv/bin/python3
    ln -s $root/bin/zmk-layer-hud $out/bin/zmk-layer-hud
    runHook postInstall
  '';

  # Wrapped in place, so the command works by either path. hyprctl comes from the
  # session, to match the running Hyprland.
  #
  # WebKit has to load libraries of its own glibc: not an inherited LD_LIBRARY_PATH's,
  # nor the system's graphics drivers, which come from a newer nixpkgs than this
  # flake's. With either, the panel starts and stays blank or fails.
  postFixup = ''
    wrapProgram $out/share/zmk-layer-hud/bin/zmk-layer-hud \
      "''${gappsWrapperArgs[@]}" \
      --unset LD_LIBRARY_PATH \
      --set __EGL_VENDOR_LIBRARY_FILENAMES ${mesa}/share/glvnd/egl_vendor.d/50_mesa.json \
      --set LIBGL_DRIVERS_PATH ${mesa}/lib/dri \
      --set GBM_BACKENDS_PATH ${mesa}/lib/gbm \
      --prefix PATH : ${lib.makeBinPath [ pythonEnv bash coreutils git procps ]}
  '';

  meta = {
    homepage = "https://github.com/rafaelromao/zmk-layer-hud";
    description = "On-screen HUD that follows the layers of a ZMK keyboard";
    license = lib.licenses.mit;
    platforms = lib.platforms.linux;
    mainProgram = "zmk-layer-hud";
  };
}
