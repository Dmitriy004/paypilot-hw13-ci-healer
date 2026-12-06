#!/usr/bin/env bash
set -euo pipefail
mode="${1:---start}"
STAND_PATH="${STAND_DIR:-../paypilot-stand}"
L11_PATH="${L11_DIR:-../l11}"
STAND_SHA="74f1995ca8e8e64e4526e374535c2c4e71a2bde1"
L11_SHA="c933eaecab798152ba1c2e032fd5e8cc8094ffbc"

clone_pinned() {
  local repo="$1" sha="$2" dest="$3"
  if [ ! -d "$dest/.git" ]; then
    git init "$dest"
    git -C "$dest" remote add origin "$repo"
    git -C "$dest" fetch --depth 1 origin "$sha"
    git -C "$dest" checkout --detach FETCH_HEAD
  fi
  test "$(git -C "$dest" rev-parse HEAD)" = "$sha"
}
# System fixes are opt-in and limited to this kit's disposable clone.
L14_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ "${L14_APPLY_SYSTEM_FIX:-0}" = "1" ]; then
  L14_DISPOSABLE="$L14_ROOT/.task/l14-dependencies/stand"
  CANONICAL_STAND="$STAND_PATH"
  if command -v cygpath >/dev/null 2>&1; then
    CANONICAL_STAND="$(cygpath -u "$CANONICAL_STAND")"
  fi
  if [ "$(realpath -m "$CANONICAL_STAND")" != "$L14_DISPOSABLE" ]; then
    echo "Refusing system patch outside disposable L14 stand clone" >&2
    exit 2
  fi
fi
clone_pinned https://github.com/sergeytkachenko/paypilot-stand-shared.git "$STAND_SHA" "$STAND_PATH"
clone_pinned https://github.com/Dmitriy004/paypilot-hw10-ai-adoption-resit.git "$L11_SHA" "$L11_PATH"
# Patch only the explicitly selected disposable daily stand. Release stays unpatched.
if [ "${L14_APPLY_SYSTEM_FIX:-0}" = "1" ]; then
  PATCH_PATH="$L14_ROOT/patches/l14-monthly-limit.patch"
  if git -C "$STAND_PATH" apply --reverse --check "$PATCH_PATH" 2>/dev/null; then
    : # already applied by --prepare-only
  else
    git -C "$STAND_PATH" apply --check "$PATCH_PATH"
    git -C "$STAND_PATH" apply "$PATCH_PATH"
  fi
fi
test -f "$L11_PATH/tests/manual/test_fx_manual.py"
test -f "$L11_PATH/tests/generated/test_fx_generated.py"
if [ "$mode" = "--prepare-only" ]; then exit 0; fi
test "$mode" = "--start"
: "${OPENAI_API_KEY:?Repository secret OPENAI_API_KEY is required; mock is forbidden}"
# The start-step environment is the only credential source. Never persist it in
# the workspace/stand clone, which is mounted into the daily evaluator.
PROFILE=clean DEFECTS= CLOCK_OVERRIDE="${CLOCK_OVERRIDE:-2026-09-15T10:00:00Z}" \
LLM_PROVIDER=openai LLM_MODEL=gpt-5-mini-2025-08-07 TRACE_CAPTURE_CONTENT=1 \
docker compose --env-file /dev/null -f "$STAND_PATH/docker-compose.yml" --project-directory "$STAND_PATH" up -d --build stand
for attempt in $(seq 1 60); do
  if curl --fail --silent http://localhost:8000/health > /dev/null; then break; fi
  sleep 2
done
curl --fail --silent http://localhost:8000/health
printf '\n'
