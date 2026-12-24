#!/bin/bash
# nested.sh start|stop|env. A headless sway for live Wayland checks away from the user's desktop.
D=${NESTED_DIR:-/tmp/bloody-nested}
case $1 in
start)
  mkdir -p "$D"
  printf 'output HEADLESS-1 resolution 1920x1200 scale 1.5\ninput * xkb_layout us\ninput * xkb_variant intl\ndefault_border none\n' > "$D/config"
  R=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
  before=$(ls "$R" | grep -E '^wayland-[0-9]+$' | sort)
  env -u WAYLAND_DISPLAY -u DISPLAY -u HYPRLAND_INSTANCE_SIGNATURE -u SWAYSOCK XDG_RUNTIME_DIR="$R" \
    WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=gles2 setsid sway -c "$D/config" > "$D/log" 2>&1 &
  P=$!; echo $P > "$D/pid"; sleep 2
  W=$(comm -13 <(echo "$before") <(ls "$R" | grep -E '^wayland-[0-9]+$' | sort) | head -1)
  [ -n "$W" ] || { echo "sway did not start, see $D/log"; exit 1; }
  echo "export WAYLAND_DISPLAY=$W SWAYSOCK=$(ls "$R"/sway-ipc.*."$P".sock 2>/dev/null); unset DISPLAY HYPRLAND_INSTANCE_SIGNATURE" > "$D/env"
  X=$(find "$HOME/.cargo/registry/src" -name 'wlr-virtual-pointer-unstable-v1.xml' 2>/dev/null | head -1)
  if [ ! -x "$D/vptr" ] && [ -n "$X" ]; then
    wayland-scanner client-header "$X" "$D/vp.h"; wayland-scanner private-code "$X" "$D/vp.c"
    gcc -I"$D" "$(dirname "$0")/vptr.c" "$D/vp.c" -lwayland-client -lm -o "$D/vptr"
  fi
  cat "$D/env";;
stop) kill "$(cat "$D/pid")";;
env) cat "$D/env";;
esac
