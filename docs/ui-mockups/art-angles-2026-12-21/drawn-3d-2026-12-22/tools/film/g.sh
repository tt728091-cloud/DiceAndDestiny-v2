#!/bin/zsh
cd /private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad/gd5; export HOME=/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad/gdhome
[ "$1" = import ] && { /opt/homebrew/bin/godot --headless --path . --import 2>&1 | grep -iE "error|warn" | grep -v -i "certificate" | head -20; exit; }
/opt/homebrew/bin/godot --path . --position 3000,3000 -- "$@" 2>&1 | grep -vE "^Godot|^Metal|^Vulkan|^OpenGL|^\s*$|certificate" | head -30
