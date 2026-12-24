#!/bin/sh
cd "$(dirname "$0")" && BLOODY_ROOT="$PWD" BLOODY_DEMO_DIR="${XDG_RUNTIME_DIR:-/tmp}/bloody-chat-preview" exec "$HOME/.cache/bloody-chat-preview/bloody" --demo "$@"
