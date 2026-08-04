#!/usr/bin/env bash
set -euo pipefail

WORK_ROOT=/root/gpufree-data/uninavid-workspace
REPO_ROOT="$WORK_ROOT/repos/NaVid-VLN-CE"
RUN_DIR="$WORK_ROOT/logs/R004-smoke1"
PYTHON="$WORK_ROOT/envs/vlnce/bin/python"
CONFIG="$WORK_ROOT/configs/R004/uninavid_r2r_smoke1.yaml"
MODEL="$WORK_ROOT/model_zoo/uninavid-7b-full-224-video-fps-1-grid-2"

source "$WORK_ROOT/env.sh"
export DISPLAY=
export __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libEGL.so.1:/usr/lib/x86_64-linux-gnu/libGLdispatch.so.0
mkdir -p "$RUN_DIR/result"

cleanup() {
  if [[ -n "${MONITOR_PID:-}" ]]; then
    kill "$MONITOR_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

nvidia-smi \
  --query-gpu=timestamp,memory.used,utilization.gpu,power.draw \
  --format=csv,noheader,nounits \
  -l 1 > "$RUN_DIR/gpu.csv" &
MONITOR_PID=$!

{
  date
  hostname
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
  "$PYTHON" --version
  git -C "$REPO_ROOT" rev-parse HEAD
  sha256sum "$CONFIG" "$WORK_ROOT/configs/R004/vlnce_task_uninavid_r2r_val_seen.yaml"
} > "$RUN_DIR/environment.txt"

cd "$REPO_ROOT"
set +e
/usr/bin/time -v "$PYTHON" "$WORK_ROOT/scripts/run_r004_episode.py" \
  --exp-config "$CONFIG" \
  --episode-id 1 \
  --model-path "$MODEL" \
  --result-path "$RUN_DIR/result" \
  --model-name uni-navid \
  --exp-save video-data \
  > "$RUN_DIR/run.log" 2>&1
EXIT_CODE=$?
set -e

printf '%s\n' "$EXIT_CODE" > "$RUN_DIR/exit_code"
exit "$EXIT_CODE"
