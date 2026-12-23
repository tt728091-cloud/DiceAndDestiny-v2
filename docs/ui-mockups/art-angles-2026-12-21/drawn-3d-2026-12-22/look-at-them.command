#!/bin/zsh
cd "${0:A:h}/stage" || exit 1
G=$(command -v godot || echo /Applications/Godot.app/Contents/MacOS/Godot); export HOME="$PWD/.home"; mkdir -p "$HOME"
[ -d .godot/imported ] || { echo "First start: preparing the models, please wait..."; "$G" --headless --path "$PWD" --import >/dev/null 2>&1; }
exec "$G" --path "$PWD" --resolution 1920x1080 "$@"
