#!/bin/sh
# Compila o commit atual da main em um worktree separado e troca o binário que ./preview.sh abre.
set -e
root=$(cd "$(dirname "$0")/.." && pwd); wt=/work/bloody-wt/preview; out="$HOME/.cache/bloody-chat-preview"
[ -d "$wt" ] || git -C "$root" worktree add -q --detach "$wt" main
git -C "$wt" checkout -q --detach main
cd "$wt"; . ./env.sh; mkdir -p "$out"; blood pkg fetch >/dev/null
blood --db /work/bloody-wt/.db/preview build bloody.main --release -o "$out/bloody.new"
mv "$out/bloody.new" "$out/bloody"; git log -1 --format='prévia: %h %s'
