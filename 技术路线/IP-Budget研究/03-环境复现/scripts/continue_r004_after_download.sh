#!/usr/bin/env bash
set -euo pipefail

WORK_ROOT=/root/gpufree-data/uninavid-workspace
PREP_LOG_DIR="$WORK_ROOT/logs/R004-prep"
DOWNLOAD_PID_FILE="$PREP_LOG_DIR/mp3d-download.pid"
ARCHIVE=/root/mp3d-download/mp3d_habitat.zip.part

if [[ ! -f "$DOWNLOAD_PID_FILE" ]]; then
  printf 'Missing download PID file: %s\n' "$DOWNLOAD_PID_FILE" >&2
  exit 1
fi

DOWNLOAD_PID=$(cat "$DOWNLOAD_PID_FILE")
printf 'Waiting for download PID %s...\n' "$DOWNLOAD_PID"
while kill -0 "$DOWNLOAD_PID" 2>/dev/null; do
  sleep 30
done

if [[ -f "${ARCHIVE}.aria2" ]]; then
  printf 'aria2 ended with an incomplete control file; stopping pipeline.\n' >&2
  exit 1
fi

printf 'Download complete. Starting selective extraction.\n'
"$WORK_ROOT/scripts/extract_mp3d_for_vlnce.sh" "$ARCHIVE" \
  "$WORK_ROOT/data/scene_dataset"

printf 'Running Habitat scene preflight.\n'
source "$WORK_ROOT/env.sh"
cd "$WORK_ROOT/repos/NaVid-VLN-CE"
"$WORK_ROOT/envs/vlnce/bin/python" "$WORK_ROOT/scripts/preflight_r004_scene.py"

printf 'Scene preflight passed. Starting R004.\n'
"$WORK_ROOT/scripts/run_r004_smoke1.sh"
printf 'R004 pipeline completed successfully.\n'
