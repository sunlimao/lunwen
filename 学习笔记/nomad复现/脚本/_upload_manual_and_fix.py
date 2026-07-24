# -*- coding: utf-8 -*-
import paramiko
from pathlib import Path

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

base = Path(__file__).parent
sftp = client.open_sftp()
sftp.put(str(base / "_server_dump_rolling_paths.py"), "/root/nomad_test/dump_rolling_paths.py")
sftp.put(str(base / "_nomad_live_camera.py"), "/root/nomad_test/nomad_live_camera.py")
sftp.put(str(base / "NoMaD手动跑测试照片.md"), "/root/nomad_test/NoMaD手动跑测试照片.md")
sftp.chmod("/root/nomad_test/dump_rolling_paths.py", 0o755)
sftp.close()
print("uploaded dump + live + md")

cmd = r"""
export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
source /root/nomad_test/.venv/bin/activate
pip install 'huggingface_hub==0.16.4' -i https://pypi.tuna.tsinghua.edu.cn/simple -q
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')"
cd /root/nomad_test
nohup python dump_rolling_paths.py > /root/nomad_test/logs/dump_paths.log 2>&1 &
echo PID=$!
sleep 2
tail -5 /root/nomad_test/logs/dump_paths.log || true
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=180)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[-1500:])
client.close()
