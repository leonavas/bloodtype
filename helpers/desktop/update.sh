#!/usr/bin/env bash
# The updater of Bloody Chat. It works on the folder that tools/install.sh installed from, whose path is in the
# file `source` beside the helpers: git pull --ff-only there, then its install script.
#
#   update.sh quiet|open|run|restart [--from=V] [--to=V] [--open=true|false] [--lang=en|pt] [--dry-run]
#
# quiet: no terminal, for the click on Update. open: the same in a floating terminal, which asks first.
# The app reads how it went in $XDG_RUNTIME_DIR/bloody-chat/update.{json,log,rc}. Codes: 0 updated, 3 already
# the latest, 130 cancelled, another one failed.

have() { command -v "$1" >/dev/null 2>&1; }
t() { case $lang in pt*) printf '%s\n' "$2" ;; *) printf '%s\n' "$1" ;; esac; }

note() {
  [ -z "$dry" ] || return 0
  mkdir -p -m 700 -- "${base%/*}" && rm -f -- "$base.rc" "$base.log" &&
    printf '{"from":"%s","to":"%s","open":%s}\n' "$from" "$to" "$open" >"$base.json"
}

finish() {
  trap - HUP INT TERM
  [ -n "$dry" ] || echo "$1" >"$base.rc"
  if [ -n "$standalone" ] && [ "$1" -ne 130 ]; then
    t "Press any key to close..." "Aperte qualquer tecla para fechar..."
    read -rsn 1 </dev/tty
  fi
  exit "$1"
}

confirm() {
  if have gum; then gum confirm "$1"; return; fi
  local answer
  read -r -p "$1 [y/N] " answer </dev/tty && [[ $answer == [yYsS]* ]]
}

pull() {
  local before after
  cd -- "$src" || { echo "error: $src is gone"; return 1; }
  before=$(git rev-parse HEAD) || return 1
  if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "error: $(t "there are changes of your own in $src" "há mudanças suas em $src")"
    return 1
  fi
  GIT_TERMINAL_PROMPT=0 git pull --ff-only || return 1
  after=$(git rev-parse HEAD)
  [ "$before" != "$after" ] || return 3
  if ! bash tools/install.sh --app "$app" --keep; then
    git reset -q --keep "$before"
    return 1
  fi
}

# The app starts again only after an update that worked: a failed one leaves it as it is.
restart() {
  local args=(--hidden)
  [ "$open" != true ] || args=(--show)
  "$app/bloody" --quit >/dev/null 2>&1
  for _ in $(seq 50); do "$app/bloody" --status >/dev/null 2>&1 || break; sleep 0.1; done
  if [ -S "$XDG_RUNTIME_DIR/systemd/private" ] && have uwsm-app; then setsid -f uwsm-app -- "$app/bloody" "${args[@]}" >/dev/null 2>&1 </dev/null
  else setsid -f "$app/bloody" "${args[@]}" >/dev/null 2>&1 </dev/null; fi
}

run() {
  trap 'finish 130' HUP INT TERM
  if [ -z "$quiet" ]; then
    local lines=("$(t "Update Bloody Chat?" "Atualizar o Bloody Chat?")" ""
      "$(t "Current version" "Versão atual"): ${from:-?}" "$(t "New version" "Versão nova"): ${to:-?}"
      "$(t "The app restarts at the end" "O app reinicia ao terminar")" "" "git -C $src pull --ff-only" "tools/install.sh")
    if have gum; then gum style --border normal --padding "1 2" "${lines[@]}"; else printf '  %s\n' "${lines[@]}"; fi
    confirm "$(t "Continue with update?" "Continuar com a atualização?")" || { t "Update cancelled" "Atualização cancelada"; finish 130; }
  fi
  if [ -n "$dry" ]; then
    t "Dry run: nothing was run." "Simulação: nada foi rodado."
    finish 0
  fi
  pull 2>&1 | tee -- "$base.log"
  local code=${PIPESTATUS[0]}
  case $code in
  0) t "Updated to ${to:-?}" "Atualizado para ${to:-?}" ;;
  3) t "Already the latest version" "Já é a versão mais recente" ;;
  *) t "The update did not go through." "A atualização não foi feita." ;;
  esac
  [ "$code" -ne 0 ] || restart
  finish "$code"
}

main() {
  local action=${1:-} self arg opts=()
  shift
  from="" to="" open=false lang=en dry="" quiet="" standalone=""
  for arg in "$@"; do
    case $arg in
    --from=* | --to=*)
      [[ ${arg#*=} =~ ^[0-9A-Za-z.+-]{0,40}$ ]] || { echo "update.sh: bad version" >&2; return 2; }
      printf -v "$(cut -d= -f1 <<<"${arg#--}")" '%s' "${arg#*=}" ;;
    --open=true) open=true ;;
    --open=false) open=false ;;
    --lang=*) lang=${arg#*=} ;;
    --dry-run) dry=1 ;;
    --quiet) quiet=1; continue ;;
    --standalone) standalone=1; continue ;;
    *) echo "update.sh: unknown option $arg" >&2; return 2 ;;
    esac
    opts+=("$arg")
  done
  self=$(readlink -f -- "${BASH_SOURCE[0]}")
  app=$(cd -- "${self%/*}/../.." && pwd)
  base=${XDG_RUNTIME_DIR:-/run/user/$UID}/bloody-chat/update
  src=$(head -n 1 "$app/source" 2>/dev/null)
  if [ "$action" != restart ] && { [ -z "$src" ] || [ ! -d "$src/.git" ] && [ ! -f "$src/.git" ]; }; then
    echo "error: this copy was not installed from a git folder" >&2
    note && { echo "error: this copy was not installed from a git folder" >"$base.log"; finish 1; }
    return 1
  fi
  case $action in
  quiet) note && setsid -f bash "$self" run --quiet "${opts[@]}" >/dev/null 2>&1 </dev/null ;;
  open)
    note || return 1
    if have omarchy-launch-floating-terminal-with-presentation; then
      setsid -f omarchy-launch-floating-terminal-with-presentation "$(printf '%q ' bash "$self" run "${opts[@]}")" >/dev/null 2>&1 </dev/null
    else
      setsid -f xdg-terminal-exec bash "$self" run --standalone "${opts[@]}" >/dev/null 2>&1 </dev/null
    fi ;;
  run) run ;;
  restart) restart ;;
  *) echo "usage: update.sh quiet|open|run|restart [--from=V] [--to=V] [--open=true|false] [--lang=en|pt] [--dry-run]" >&2; return 2 ;;
  esac
}

# All of it is read before it runs: the update writes this file again.
main "$@"; exit $?
