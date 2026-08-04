#!/usr/bin/env bash
set -euo pipefail

ARCHIVE=${1:-/root/mp3d-download/mp3d_habitat.zip.part}
DEST=${2:-/root/gpufree-data/uninavid-workspace/data/scene_dataset}

if [[ ! -f "$ARCHIVE" ]]; then
  printf 'Archive not found: %s\n' "$ARCHIVE" >&2
  exit 1
fi

if [[ -f "${ARCHIVE}.aria2" ]]; then
  printf 'Download is incomplete: %s\n' "${ARCHIVE}.aria2" >&2
  exit 1
fi

printf 'Testing ZIP integrity...\n'
unzip -tq "$ARCHIVE"

mkdir -p "$DEST"
AVAILABLE_KB=$(df --output=avail "$DEST" | tail -1 | tr -d ' ')

# The selected files occupy about 5.90 GiB. Require 8 GiB to leave margin.
if (( AVAILABLE_KB < 8388608 )); then
  printf 'Insufficient data-disk space: %s KiB available\n' "$AVAILABLE_KB" >&2
  exit 1
fi

mkdir -p "$DEST"
printf 'Extracting only GLB scenes and navmeshes to %s...\n' "$DEST"
unzip -q "$ARCHIVE" 'mp3d/*.glb' 'mp3d/*.navmesh' -d "$DEST"

GLB_COUNT=$(find "$DEST/mp3d" -type f -name '*.glb' | wc -l)
NAVMESH_COUNT=$(find "$DEST/mp3d" -type f -name '*.navmesh' | wc -l)

printf 'GLB_COUNT=%s\n' "$GLB_COUNT"
printf 'NAVMESH_COUNT=%s\n' "$NAVMESH_COUNT"
du -sh "$DEST/mp3d"

if [[ "$GLB_COUNT" -ne 90 || "$NAVMESH_COUNT" -ne 90 ]]; then
  printf 'Unexpected scene counts; preserving archive for diagnosis.\n' >&2
  exit 1
fi

rm "$ARCHIVE"
printf 'Extraction verified; temporary archive removed.\n'
df -h / "$DEST"
