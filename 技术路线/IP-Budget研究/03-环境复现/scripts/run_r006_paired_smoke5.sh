#!/usr/bin/env bash
set -euo pipefail

WORK_ROOT=/root/gpufree-data/uninavid-workspace
REPO_ROOT="$WORK_ROOT/repos/NaVid-VLN-CE"
RUN_ROOT="$WORK_ROOT/logs/R006-observation-smoke5"
PYTHON="$WORK_ROOT/envs/vlnce/bin/python"
CONFIG="$WORK_ROOT/configs/R006/uninavid_r2r_observation_smoke5.yaml"
MODEL="$WORK_ROOT/model_zoo/uninavid-7b-full-224-video-fps-1-grid-2"

source "$WORK_ROOT/env.sh"
export DISPLAY=
export __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libEGL.so.1:/usr/lib/x86_64-linux-gnu/libGLdispatch.so.0
mkdir -p "$RUN_ROOT"

cleanup() {
  if [[ -n "${MONITOR_PID:-}" ]]; then
    kill "$MONITOR_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

nvidia-smi \
  --query-gpu=timestamp,memory.used,utilization.gpu,power.draw \
  --format=csv,noheader,nounits \
  -l 1 > "$RUN_ROOT/gpu.csv" &
MONITOR_PID=$!

{
  date
  hostname
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
  "$PYTHON" --version
  git -C "$REPO_ROOT" rev-parse HEAD
  git -C "$WORK_ROOT/repos/Uni-NaVid" rev-parse HEAD
  sha256sum "$CONFIG" "$WORK_ROOT/scripts/run_r006_observation.py"
} > "$RUN_ROOT/environment.txt"

run_variant() {
  local name=$1
  local token_log_arg=()
  local variant_dir="$RUN_ROOT/$name"
  mkdir -p "$variant_dir/result"
  if [[ "$name" == "tokenlog" ]]; then
    token_log_arg=(--token-log "$variant_dir/token_steps.jsonl")
  fi

  cd "$REPO_ROOT"
  set +e
  /usr/bin/time -v "$PYTHON" "$WORK_ROOT/scripts/run_r006_observation.py" \
    --exp-config "$CONFIG" \
    --episode-ids 1 2 3 4 5 \
    --model-path "$MODEL" \
    --result-path "$variant_dir/result" \
    --exp-save data \
    --run-id "R006-$name" \
    "${token_log_arg[@]}" \
    > "$variant_dir/run.log" 2>&1
  local exit_code=$?
  set -e
  printf '%s\n' "$exit_code" > "$variant_dir/exit_code"
  return "$exit_code"
}

run_variant control
run_variant tokenlog
printf '0\n' > "$RUN_ROOT/exit_code"
