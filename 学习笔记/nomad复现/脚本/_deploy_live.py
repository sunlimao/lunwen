# -*- coding: utf-8 -*-
"""Upload live camera script, make test video from context frames, run demo."""
import paramiko
from pathlib import Path

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"

files = {
    Path(__file__).with_name("_nomad_live_camera.py"): "/root/nomad_test/nomad_live_camera.py",
    Path(__file__).with_name("_smoke_test_nomad.py"): "/root/nomad_test/smoke_test_nomad.py",
}

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)
sftp = client.open_sftp()
for local, remote in files.items():
    sftp.put(str(local), remote)
    sftp.chmod(remote, 0o755)
    print("uploaded", remote)
sftp.close()

# 1) make a short looping mp4 from existing context pngs (no camera needed)
# 2) smoke test
# 3) live script on that video, 8 paths, headless, max 40 frames
cmd = r"""
set -e
source /root/nomad_test/.venv/bin/activate
cd /root/nomad_test
mkdir -p runs/live_camera datasets

python << 'PY'
import cv2
from pathlib import Path
ctx = Path('/root/nomad_test/nomad_live_input_v1/current/context')
imgs = sorted(list(ctx.glob('*.png')) + list(ctx.glob('*.jpg')))
print('context_images', len(imgs))
assert imgs, 'no context images'
frames = []
for p in imgs:
    im = cv2.imread(str(p))
    if im is None:
        continue
    im = cv2.resize(im, (640, 480))
    frames.append(im)
# loop to ~60 frames for a short stream
out = Path('/root/nomad_test/datasets/context_loop.mp4')
w = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), 10, (640, 480))
for i in range(60):
    w.write(frames[i % len(frames)])
w.release()
print('wrote', out, 'frames', 60)
PY

echo '===== SMOKE ====='
python smoke_test_nomad.py --num-samples 8

echo '===== LIVE VIDEO DEMO ====='
python nomad_live_camera.py \
  --source /root/nomad_test/datasets/context_loop.mp4 \
  --num-samples 8 \
  --headless \
  --max-frames 40 \
  --save-dir /root/nomad_test/runs/live_camera

echo '===== OUTPUTS ====='
ls -lah /root/nomad_test/runs/live_camera/
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
print(stdout.read().decode("utf-8", errors="replace"))
err = stderr.read().decode("utf-8", errors="replace")
if err.strip():
    print("STDERR:", err[-5000:])
print("EXIT:", stdout.channel.recv_exit_status())
client.close()
