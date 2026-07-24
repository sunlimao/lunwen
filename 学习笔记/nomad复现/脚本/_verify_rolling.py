# -*- coding: utf-8 -*-
"""Fix deps, build video from rolling_test full_context, run NoMaD 8-path demo."""
import paramiko
from pathlib import Path

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)

# re-upload latest scripts
sftp = client.open_sftp()
for local_name, remote in [
    ("_nomad_live_camera.py", "/root/nomad_test/nomad_live_camera.py"),
    ("_smoke_test_nomad.py", "/root/nomad_test/smoke_test_nomad.py"),
]:
    local = Path(__file__).with_name(local_name)
    sftp.put(str(local), remote)
    print("uploaded", remote)
sftp.close()

cmd = r"""
set -e
export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
source /root/nomad_test/.venv/bin/activate
cd /root/nomad_test

echo '[1] pin huggingface_hub for diffusers 0.11.1'
pip install 'huggingface_hub==0.16.4' -i https://pypi.tuna.tsinghua.edu.cn/simple -q
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')"

echo '[2] build mp4 from full_context (useful 0..169)'
python << 'PY'
import cv2
from pathlib import Path
ctx = Path('/root/nomad_test/nomad_rolling_test_v1/full_context')
# prefer numeric sort
paths = sorted(ctx.glob('*.png'), key=lambda p: int(p.stem))
# useful_end_idx: 169
paths = [p for p in paths if int(p.stem) <= 169]
print('frames', len(paths), 'first', paths[0].name, 'last', paths[-1].name)
im0 = cv2.imread(str(paths[0]))
h, w = im0.shape[:2]
out = Path('/root/nomad_test/datasets/rolling_full_context.mp4')
out.parent.mkdir(parents=True, exist_ok=True)
writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), 10, (w, h))
for p in paths:
    im = cv2.imread(str(p))
    if im is None:
        continue
    if im.shape[0] != h or im.shape[1] != w:
        im = cv2.resize(im, (w, h))
    writer.write(im)
writer.release()
print('wrote', out, 'size_mb', out.stat().st_size/1e6)
PY

echo '[3] smoke with rolling images (num_samples=8)'
# temporarily point smoke finder - instead run live on video
python nomad_live_camera.py \
  --source /root/nomad_test/datasets/rolling_full_context.mp4 \
  --num-samples 8 \
  --headless \
  --max-frames 50 \
  --infer-every 5 \
  --goal /root/nomad_test/nomad_rolling_test_v1/goal.png \
  --save-dir /root/nomad_test/runs/rolling_goal

echo '[4] also undirected (no goal) short run'
python nomad_live_camera.py \
  --source /root/nomad_test/datasets/rolling_full_context.mp4 \
  --num-samples 8 \
  --headless \
  --max-frames 30 \
  --infer-every 5 \
  --save-dir /root/nomad_test/runs/rolling_explore

echo '[5] outputs'
ls -lah /root/nomad_test/runs/rolling_goal/ /root/nomad_test/runs/rolling_explore/
python - << 'PY'
import numpy as np
from pathlib import Path
for d in ['rolling_goal','rolling_explore']:
    p = Path(f'/root/nomad_test/runs/{d}/last_actions.npy')
    if p.exists():
        a = np.load(p)
        print(d, 'shape', a.shape, 'mean_abs', float(np.abs(a).mean()), 'sample0_wp0', a[0,0])
PY
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=900)
print(stdout.read().decode("utf-8", errors="replace"))
err = stderr.read().decode("utf-8", errors="replace")
if err.strip():
    print("STDERR:", err[-6000:])
print("EXIT:", stdout.channel.recv_exit_status())
client.close()
