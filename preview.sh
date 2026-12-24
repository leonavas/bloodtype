#!/bin/sh
cd "$(dirname "$0")" && BLOODY_ROOT="$PWD" exec "$HOME/.cache/bloody-chat-preview/bloody" --demo "$@"
