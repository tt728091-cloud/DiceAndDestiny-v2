#!/usr/bin/env bash
set -euo pipefail

REPOSITORY_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLIENT_ROOT="${REPOSITORY_ROOT}/dice-and-destiny-client"
SERVER_ROOT="${REPOSITORY_ROOT}/dice-and-destiny-server"
WORKSPACE_RUNTIME_ROOT="${CLIENT_ROOT}/.godot/runtime"
WORKSPACE_STATE_ROOT="${WORKSPACE_RUNTIME_ROOT}/workspace"
LOG_ROOT="${WORKSPACE_RUNTIME_ROOT}/logs"
GODOT_BIN="${GODOT_BIN:-godot}"

mkdir -p "${WORKSPACE_STATE_ROOT}" "${LOG_ROOT}" "${WORKSPACE_RUNTIME_ROOT}/runs"

"${SERVER_ROOT}/scripts/build_native.sh" --if-needed

# Godot needs an import before the first run of a brand-new worktree (no
# global-class cache yet), whenever a checkout or pull brings an asset whose
# imported file this checkout has not built yet (a new or changed .import), and
# whenever it adds, moves or renames a `class_name` script the global-class
# cache does not list at its path (scripts using that name fail to parse).
# Import under a workspace-local lock so the run is as reliable as later runs,
# even if two commands start at the same time.
class_cache_stale() {
  local cache="${CLIENT_ROOT}/.godot/global_script_class_cache.cfg"
  local declared cached
  declared="$(cd "${CLIENT_ROOT}" \
    && { grep -r -E --include='*.gd' --exclude-dir=.godot '^class_name[[:space:]]+[A-Za-z_][A-Za-z0-9_]*' . || true; } \
    | sed -E 's#^\./([^:]*):class_name[[:space:]]+([A-Za-z_][A-Za-z0-9_]*).*#\2 res://\1#' \
    | LC_ALL=C sort)"
  cached="$(paste -d ' ' \
    <(sed -n -E 's/^"class": &"([^"]*)",?$/\1/p' "${cache}") \
    <(sed -n -E 's/^"path": "([^"]*)",?$/\1/p' "${cache}") \
    | LC_ALL=C sort)"
  [[ "${declared}" != "${cached}" ]]
}

import_missing() {
  [[ -f "${CLIENT_ROOT}/.godot/global_script_class_cache.cfg" ]] || return 0
  class_cache_stale && return 0
  local path
  while IFS= read -r path; do
    [[ -f "${CLIENT_ROOT}/${path#res://}" ]] || return 0
  done < <(find "${CLIENT_ROOT}" -path "${CLIENT_ROOT}/.godot" -prune -o -name '*.import' -print0 \
    | xargs -0 grep -h -o '^dest_files=\["res://[^"]*"' 2>/dev/null \
    | sed -e 's/^dest_files=\["//' -e 's/"$//')
  return 1
}

ensure_imported() {
  if ! import_missing; then
    return
  fi
  import_log="$(mktemp "${LOG_ROOT}/godot-import.XXXXXX")"
  "${GODOT_BIN}" \
    --headless \
    --editor \
    --path "${CLIENT_ROOT}" \
    --log-file "${import_log}" \
    --import \
    --quit
}

if command -v lockf >/dev/null 2>&1; then
  exec 9>"${WORKSPACE_RUNTIME_ROOT}/import.lock"
  lockf 9
  ensure_imported
  exec 9>&-
else
  ensure_imported
fi

isolated_run=0
for argument in "$@"; do
  case "${argument}" in
    --script|-s)
      isolated_run=1
      ;;
    --path)
      echo "scripts/godot.sh owns --path; pass only Godot arguments after the project path" >&2
      exit 2
      ;;
  esac
done

run_root=""
cleanup() {
  if [[ -n "${run_root}" && -d "${run_root}" ]]; then
    rm -rf "${run_root}"
  fi
}
trap cleanup EXIT INT TERM

# Published cards, card trees, abilities, and admin prices/types are tracked in
# the repository so they can be committed. Script tests get an empty disposable
# directory instead, so they never edit tracked content.
if [[ "${isolated_run}" == "1" ]]; then
  run_root="$(mktemp -d "${WORKSPACE_RUNTIME_ROOT}/runs/run.XXXXXX")"
  runtime_root="${run_root}/client"
  state_root="${run_root}/server"
  authored_root="${run_root}/authored"
else
  runtime_root="${WORKSPACE_STATE_ROOT}/client"
  state_root="${WORKSPACE_STATE_ROOT}/server"
  authored_root="${SERVER_ROOT}/content/authored"
fi

mkdir -p \
  "${authored_root}" \
  "${runtime_root}" \
  "${state_root}/battles" \
  "${state_root}/scenarios" \
  "${state_root}/snapshots" \
  "${state_root}/history"

export DICE_AND_DESTINY_RUNTIME_ROOT="${runtime_root}"
export DICE_AND_DESTINY_CONTENT_ROOT="${SERVER_ROOT}/content"
export DICE_AND_DESTINY_AUTHORED_ROOT="${authored_root}"
export DICE_AND_DESTINY_RUN_STATE_ROOT="${SERVER_ROOT}/save/run_players"
export DICE_AND_DESTINY_BATTLE_STATE_ROOT="${state_root}/battles"
export DICE_AND_DESTINY_SCENARIO_STATE_ROOT="${state_root}/scenarios"
export DICE_AND_DESTINY_SNAPSHOT_STATE_ROOT="${state_root}/snapshots"
export DICE_AND_DESTINY_HISTORY_STATE_ROOT="${state_root}/history"
export DICE_AND_DESTINY_SCENARIO_ROOT="${SERVER_ROOT}/scenarios"

# The omniscient authority transcript has three independent gates: the native
# debug build tag, the caller's explicit opt-in, and this project development
# setting. Always replace inherited path/project values so one workspace can
# never write into another checkout.
if grep -Eq '^development/enable_authority_transcript=true$' "${CLIENT_ROOT}/project.godot"; then
  export DICE_AND_DESTINY_AUTHORITY_TRANSCRIPT_PROJECT_ENABLED=1
else
  export DICE_AND_DESTINY_AUTHORITY_TRANSCRIPT_PROJECT_ENABLED=0
fi
export DICE_AND_DESTINY_AUTHORITY_TRANSCRIPT_PATH="${runtime_root}/user/debug/authority-transcript.jsonl"

# Port zero asks the OS for a free ephemeral port. Always replace inherited
# values so a shell-level fixed port cannot accidentally reintroduce collisions.
export DICE_AND_DESTINY_INSPECTOR_PORT=0

log_file="$(mktemp "${LOG_ROOT}/godot.XXXXXX")"

godot_arguments=(--path "${CLIENT_ROOT}" --log-file "${log_file}")

set +e
"${GODOT_BIN}" "${godot_arguments[@]}" "$@"
status=$?
set -e
exit "${status}"
