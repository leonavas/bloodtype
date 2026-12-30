#!/usr/bin/env bash
# Installs Bloodtype for this user, from this folder.
#
#   tools/install.sh [--bar] [--binary FILE] [--app DIR] [--dry-run]
#   tools/install.sh --remove [--dry-run]
#
# It writes: ~/.local/share/bloody-chat (app, helpers, assets), a link in ~/.local/bin, a desktop entry and an icon.
# --bar also copies the widget to ~/.config/omarchy/plugins and puts it on the bar. It does not make the app the
# default for any link, does not start it, and does not touch accounts. --remove keeps the accounts and settings.
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
data=${XDG_DATA_HOME:-$HOME/.local/share}
app=$data/bloody-chat bar="" binary="" dry="" remove="" keep=""
id=leonavas.bloodtype
plugins=${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/plugins
while [ $# -gt 0 ]; do
  case $1 in
  --bar) bar=1 ;;
  --binary) binary=$(readlink -f -- "$2"); shift ;;
  --app) app=$2; shift ;;
  --keep) keep=1 ;;
  --dry-run) dry=1 ;;
  --remove) remove=1 ;;
  *) sed -n '2,10s/^# \{0,1\}//p' "$0"; exit 2 ;;
  esac
  shift
done

do_() { if [ -n "$dry" ]; then printf 'would run: %s\n' "$(printf '%q ' "$@")"; else "$@"; fi; }
put() { if [ -n "$dry" ]; then echo "would write: $1"; cat >/dev/null; else mkdir -p -- "${1%/*}"; cat >"$1.new"; mv -f -- "$1.new" "$1"; fi; }

entry=$data/applications/bloodtype.desktop
icon=$data/icons/hicolor/512x512/apps/bloodtype.png
themed=$data/icons/hicolor/scalable/apps/bloodtype.svg
template=${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/icons/papercraft/bloodtype.svg.tpl
link=$HOME/.local/bin/bloody

if [ -n "$remove" ]; then
  [ ! -x "$app/bloody" ] || do_ "$app/bloody" --quit || true
  if [ -e "$plugins/$id" ]; then
    ! command -v omarchy-shell >/dev/null || do_ omarchy-shell shell setPluginEnabled "$id" false || true
    do_ rm -r -- "$plugins/$id"
    ! command -v omarchy-shell >/dev/null || do_ omarchy-shell shell rescanPlugins || true
  fi
  # Accounts of WhatsApp live in the same folder: only what this script wrote goes.
  for x in "$app/bloody" "$app/helpers" "$app/assets" "$app/source" "$entry" "$icon" "$themed" "$template" "$link" "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/bloodtype.desktop"; do
    [ ! -e "$x" ] && [ ! -L "$x" ] || do_ rm -r -- "$x"
  done
  ! command -v omarchy-theme-set-icons >/dev/null || do_ omarchy-theme-set-icons || true
  exit 0
fi

if [ -z "$binary" ]; then
  binary=$root/target/install/bloody
  # shellcheck disable=SC1091
  . "$root/env.sh"
  command -v blood >/dev/null || { echo "install: the Blood compiler was not found; pass --binary FILE" >&2; exit 1; }
  do_ mkdir -p "$root/target/install"
  (cd "$root" && do_ blood pkg fetch && do_ blood build bloody.main --release -o "$binary") || { echo "install: the build failed" >&2; exit 1; }
elif [ ! -x "$binary" ]; then
  echo "install: $binary is not a program" >&2
  exit 1
fi

do_ mkdir -p -- "$app" "$HOME/.local/bin"
for x in helpers assets; do
  do_ rm -rf -- "$app/$x.new"
  do_ cp -r -- "$root/$x" "$app/$x.new"
  [ -n "$dry" ] || find "$app/$x.new" -name __pycache__ -prune -exec rm -r {} +
  do_ rm -rf -- "$app/$x"
  do_ mv -T -- "$app/$x.new" "$app/$x"
done
do_ install -m 755 -- "$binary" "$app/bloody.new"
do_ mv -f -- "$app/bloody.new" "$app/bloody"
put "$app/source" <<<"$root"
do_ ln -sfn -- "$app/bloody" "$link"
put "$icon" <"$root/docs/marca/icone/icone-512.png"
if command -v omarchy-theme-set-icons >/dev/null; then
  put "$template" <"$root/assets/bloodtype.svg.tpl"
  # Omarchy keeps an icon that is a plain file, and older versions of this script wrote one.
  [ -L "$themed" ] || [ ! -e "$themed" ] || do_ rm -- "$themed"
fi
put "$entry" <<EOT
[Desktop Entry]
Type=Application
Name=Bloodtype
GenericName=Chat
Comment=WhatsApp and Slack in one inbox
Comment[pt_BR]=WhatsApp e Slack em uma só caixa de entrada
Exec="$app/bloody" %u
Icon=bloodtype
Categories=Network;InstantMessaging;
Keywords=whatsapp;slack;chat;messages;
MimeType=x-scheme-handler/bloody;x-scheme-handler/slack;x-scheme-handler/whatsapp;
StartupWMClass=bloodtype
StartupNotify=false
EOT
! command -v update-desktop-database >/dev/null || do_ update-desktop-database -q "$data/applications" || true
! command -v omarchy-theme-set-icons >/dev/null || do_ omarchy-theme-set-icons || true

if [ -n "$bar" ] || { [ -n "$keep" ] && [ -d "$plugins/$id" ]; }; then
  do_ mkdir -p -- "$plugins"
  do_ rm -rf -- "$plugins/.$id.new"
  do_ cp -r -- "$root/plugin" "$plugins/.$id.new"
  do_ rm -rf -- "$plugins/$id"
  do_ mv -T -- "$plugins/.$id.new" "$plugins/$id"
  ! command -v omarchy-shell >/dev/null || do_ omarchy-shell shell rescanPlugins >/dev/null || true
fi
if [ -n "$bar" ]; then
  if command -v omarchy >/dev/null; then
    do_ omarchy plugin validate "$plugins/$id"
    for _ in $(seq 40); do
      [ -z "$dry" ] || break
      ! omarchy plugin list --json | grep -q "\"$id\"" || break
      sleep 0.1
    done
    do_ omarchy plugin enable "$id" --section right
  else
    echo "install: omarchy was not found: the widget is in $plugins/$id" >&2
  fi
fi
[ -n "$dry" ] || echo "Installed in $app. Start it with: bloody"
