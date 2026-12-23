#!/bin/zsh
R=${0:A:h:h}; s=$1; shift
BLENDER_USER_RESOURCES=$R/bu2 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P $R/tools/$s "$@" 2>&1 | grep -v -E "^\s*$|Saved:|^Blender|quit|sculpt|Read prefs" | tail -${TAILN:-25}
