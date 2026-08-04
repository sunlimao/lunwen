#!/usr/bin/env bash
set -euo pipefail

WORK_ROOT=/root/gpufree-data/uninavid-workspace

mkdir -p \
  "$WORK_ROOT/repos" \
  "$WORK_ROOT/envs" \
  "$WORK_ROOT/conda-pkgs" \
  "$WORK_ROOT/cache/pip" \
  "$WORK_ROOT/cache/huggingface" \
  "$WORK_ROOT/cache/torch" \
  "$WORK_ROOT/cache/xdg" \
  "$WORK_ROOT/data" \
  "$WORK_ROOT/model_zoo" \
  "$WORK_ROOT/logs" \
  "$WORK_ROOT/scripts"

install -m 0644 /dev/null "$WORK_ROOT/env.sh"
printf '%s\n' \
  'export UNINAVID_WORK_ROOT=/root/gpufree-data/uninavid-workspace' \
  'export CONDA_PKGS_DIRS=$UNINAVID_WORK_ROOT/conda-pkgs' \
  'export PIP_CACHE_DIR=$UNINAVID_WORK_ROOT/cache/pip' \
  'export HF_HOME=$UNINAVID_WORK_ROOT/cache/huggingface' \
  'export TORCH_HOME=$UNINAVID_WORK_ROOT/cache/torch' \
  'export XDG_CACHE_HOME=$UNINAVID_WORK_ROOT/cache/xdg' \
  'export PATH=/opt/conda/bin:$PATH' \
  > "$WORK_ROOT/env.sh"

BASHRC_LINE='source /root/gpufree-data/uninavid-workspace/env.sh'
if ! grep -Fqx "$BASHRC_LINE" /root/.bashrc; then
  printf '\n%s\n' "$BASHRC_LINE" >> /root/.bashrc
fi

source "$WORK_ROOT/env.sh"
printf 'WORK_ROOT=%s\n' "$WORK_ROOT"
printf 'CONDA_PKGS_DIRS=%s\n' "$CONDA_PKGS_DIRS"
printf 'PIP_CACHE_DIR=%s\n' "$PIP_CACHE_DIR"
df -h "$WORK_ROOT"

