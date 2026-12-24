#!/bin/bash
# desk.sh start|stop|run CMD...: a private Omarchy desktop for tests: own runtime folder, D-Bus, home and
# Hyprland (inside a headless sway). Nothing in it can reach the user's session.
D=${DESK_DIR:-/tmp/bloody-desk}
SHELL_SRC=${OMARCHY_PATH:-/usr/share/omarchy}
ROOT=$(cd "$(dirname "$0")/.." && pwd)

clean_env() {
  env -i PATH="/usr/local/bin:/usr/bin:$SHELL_SRC/bin" HOME="$D/home" USER="$USER" LANG="${DESK_LANG:-en_US.UTF-8}" TERM=dumb \
    OMARCHY_PATH="$SHELL_SRC" XDG_RUNTIME_DIR="$D/run" XDG_CURRENT_DESKTOP=Hyprland XDG_SESSION_TYPE=wayland GVFS_DISABLE_FUSE=1 DBUS_SYSTEM_BUS_ADDRESS="unix:path=$D/none" "$@"
}

wait_for() { for _ in $(seq 100); do eval "$1" && return 0; sleep 0.1; done; echo "desk.sh: timeout: $1" >&2; return 1; }

start() {
  stop
  mkdir -p "$D/run" "$D/home/.config/omarchy/plugins" "$D/home/.local/state/omarchy/current" "$D/home/.cache" && chmod 700 "$D/run"
  local theme=${DESK_THEME:-$HOME/.local/state/omarchy/current/theme}
  rm -rf "$D/home/.local/state/omarchy/current/theme"
  cp -rL "$theme" "$D/home/.local/state/omarchy/current/theme"
  clean_env setsid dbus-daemon --session --nofork --address="unix:path=$D/run/bus" > "$D/dbus.log" 2>&1 &
  wait_for '[ -S "$D/run/bus" ]' || return 1
  printf 'output HEADLESS-1 resolution %s scale 1\ndefault_border none\n' "${DESK_SIZE:-1600x1000}" > "$D/sway.conf"
  clean_env DBUS_SESSION_BUS_ADDRESS="unix:path=$D/run/bus" WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=gles2 \
    setsid sway -c "$D/sway.conf" > "$D/sway.log" 2>&1 &
  wait_for 'ls "$D/run"/wayland-* >/dev/null 2>&1' || return 1
  local outer; outer=$(basename "$(ls "$D/run"/wayland-* | grep -v lock | head -1)")
  clean_env python3 "$ROOT/tools/wlproxy.py" "$D/run/outer" "$D/run/$outer" > "$D/proxy.log" 2>&1 &
  wait_for '[ -S "$D/run/outer" ]' || return 1
  cat > "$D/hypr.lua" <<LUA
hl.config({ misc = { disable_hyprland_logo = true, disable_splash_rendering = true, disable_autoreload = true }, animations = { enabled = ${DESK_ANIM:-false} }, general = { gaps_in = 5, gaps_out = 10 }, ecosystem = { no_update_news = true, no_donation_nag = true } })
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "${DESK_SCALE:-1}" })
LUA
  clean_env DBUS_SESSION_BUS_ADDRESS="unix:path=$D/run/bus" WAYLAND_DISPLAY=outer HYPRLAND_NO_CRASHREPORTER=1 HYPRLAND_NO_SD_VARS=1 HYPRLAND_NO_SD_TARGET=1 HYPRLAND_NO_SD_NOTIFY=1 HYPRLAND_NO_RT=1 \
    setsid sh -c 'ulimit -c 0; exec Hyprland "$@"' sh -c "$D/hypr.lua" > "$D/hypr.log" 2>&1 &
  wait_for 'ls "$D/run"/hypr/*/.socket2.sock >/dev/null 2>&1' || return 1
  wait_for '[ "$(ls "$D/run" | grep -cE "^wayland-[0-9]+$")" -ge 2 ]' || return 1
  sleep 1; clean_env HYPRLAND_INSTANCE_SIGNATURE="$(ls "$D/run/hypr" | head -1)" hyprctl dismissnotify >/dev/null 2>&1 || true
  local inner; inner=$(ls "$D/run" | grep -E '^wayland-[0-9]+$' | grep -vx "$outer" | head -1)
  local sig; sig=$(basename "$(dirname "$(ls "$D/run"/hypr/*/.socket2.sock | head -1)")")
  echo "WAYLAND_DISPLAY=$inner HYPRLAND_INSTANCE_SIGNATURE=$sig DBUS_SESSION_BUS_ADDRESS=unix:path=$D/run/bus" > "$D/env"
  cat "$D/env"
}

# sway has file capabilities, so its environment cannot be read: it is known by its config.
ours() { { grep -lzx "XDG_RUNTIME_DIR=$D/run" /proc/[0-9]*/environ; grep -lzxF "$D/sway.conf" /proc/[0-9]*/cmdline; } 2>/dev/null | cut -d/ -f3; }

stop() {
  local p; p=$(ours); [ -z "$p" ] || kill $p 2>/dev/null
  for _ in 1 2 3 4 5 6 7 8 9 10; do [ -n "$(ours)" ] || break; sleep 0.2; done
  p=$(ours); [ -z "$p" ] || kill -9 $p 2>/dev/null
  for m in gvfs doc; do ! grep -q " $D/run/$m " /proc/mounts || fusermount3 -uz "$D/run/$m"; done
  rm -rf "$D/run" "$D/env"
}

case $1 in
start) start;;
ours) ours;;
stop) stop;;
run) shift; clean_env $(cat "$D/env") "$@";;
spawn) shift; clean_env $(cat "$D/env") setsid "$@" > "$D/spawn-$(basename "$1").log" 2>&1 &;;
*) sed -n 2,3p "$0"; exit 2;;
esac
