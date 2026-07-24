# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
echo '=== video devices ==='
ls -la /dev/video* 2>/dev/null || echo no_video_dev
echo '=== cv2 cam test ==='
source /root/nomad_test/.venv/bin/activate
python << 'PY'
import cv2
print('cv2', cv2.__version__)
for i in range(4):
    cap = cv2.VideoCapture(i)
    ok = cap.isOpened()
    ret, frame = (False, None)
    if ok:
        ret, frame = cap.read()
    shape = None if frame is None else frame.shape
    print(f'cam{i}: opened={ok} read={ret} shape={shape}')
    cap.release()
PY
echo '=== weight ==='
ls -lah /root/nomad_test/visualnav-transformer-main/deployment/model_weights/nomad.pth
echo '=== existing smoke ==='
ls -la /root/nomad_test/smoke_test_nomad.py 2>/dev/null || echo no_smoke_yet
ls /root/nomad_test/nomad_live_input_v1/current/context 2>/dev/null | head
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
err = stderr.read().decode("utf-8", errors="replace")
if err.strip():
    print("STDERR:", err[-2000:])
client.close()
