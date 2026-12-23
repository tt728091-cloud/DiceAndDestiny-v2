#!/bin/zsh
# Double-click to look at the Drowned Regent yourself. The first start prepares the pictures and takes longer.
cd "${0:A:h}/stage" || exit 1
G=$(command -v godot || echo /Applications/Godot.app/Contents/MacOS/Godot); export HOME="$PWD/.home"; mkdir -p "$HOME"
[ -d .godot/imported ] || { echo "First start: preparing the pictures, please wait..."; "$G" --headless --path "$PWD" --import >/dev/null 2>&1; }
exec "$G" --path "$PWD" --resolution 1920x1080 "$@"
