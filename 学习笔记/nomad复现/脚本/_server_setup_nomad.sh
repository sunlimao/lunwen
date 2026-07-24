#!/bin/bash
# NoMaD env setup — 仅操作 /root/nomad_test，国内镜像优先
set -e
cd /root/nomad_test

pkill -f "/root/nomad_test/.venv/bin/pip" 2>/dev/null || true
sleep 2

mkdir -p logs .pip visualnav-transformer-main/deployment/model_weights

cat > /root/nomad_test/.pip/pip.conf << 'EOF'
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = pypi.tuna.tsinghua.edu.cn mirrors.aliyun.com download.pytorch.org
timeout = 180
EOF

# 锁定 torch，防止 tuna 最新版把 cu124 顶掉
cat > /root/nomad_test/.pip/constraints.txt << 'EOF'
torch==2.6.0+cu124
torchvision==0.21.0+cu124
EOF

export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
export HF_ENDPOINT=https://hf-mirror.com

# 重建干净 venv，避免混入错误的 torch 2.13
rm -rf .venv
/usr/bin/python3 -m venv .venv
source .venv/bin/activate
pip install -U pip setuptools wheel

echo "[1/4] install torch 2.6.0+cu124 (aliyun)..." | tee logs/setup_all.log
pip install torch==2.6.0+cu124 torchvision==0.21.0+cu124 \
  -f https://mirrors.aliyun.com/pytorch-wheels/cu124/ \
  2>&1 | tee logs/pip_torch.log

python - << 'PY'
import torch
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.version.cuda)
assert torch.cuda.is_available(), "CUDA not available"
print("TORCH_OK")
PY

echo "[2/4] install deps (pin torch)..." | tee -a logs/setup_all.log
pip install numpy matplotlib pyyaml opencv-python-headless Pillow tqdm \
  efficientnet-pytorch warmup-scheduler "diffusers==0.11.1" einops gdown prettytable \
  -c /root/nomad_test/.pip/constraints.txt \
  2>&1 | tee logs/pip_deps.log

echo "[3/4] install local packages..." | tee -a logs/setup_all.log
pip install -e visualnav-transformer-main/train/ --no-deps 2>&1 | tee logs/pip_vint.log
pip install -e diffusion_policy-main/ --no-deps 2>&1 | tee logs/pip_dp.log
pip install hydra-core omegaconf dill \
  -c /root/nomad_test/.pip/constraints.txt \
  2>&1 | tee -a logs/pip_dp.log || true

echo "[4/4] weights (Drive 在国内常失败)..." | tee -a logs/setup_all.log
gdown --folder "https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg" \
  -O /root/nomad_test/visualnav-transformer-main/deployment/model_weights_dl \
  2>&1 | tee logs/gdown.log \
  || echo "GDOWN_FAILED" | tee -a logs/gdown.log

if [ -d visualnav-transformer-main/deployment/model_weights_dl ]; then
  find visualnav-transformer-main/deployment/model_weights_dl -name "*.pth" \
    -exec cp -n {} visualnav-transformer-main/deployment/model_weights/ \;
fi

python - << 'PY'
import torch
print("FINAL", torch.__version__, torch.cuda.is_available())
x = torch.randn(1, 3, 96, 96, device="cuda")
print("cuda_tensor_ok", x.device)
PY

echo DONE > logs/setup_done.flag
echo ALL_DONE | tee -a logs/setup_all.log
df -h / | tee -a logs/setup_all.log
