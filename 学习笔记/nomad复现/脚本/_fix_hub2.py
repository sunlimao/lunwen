# -*- coding: utf-8 -*-
import paramiko
from pathlib import Path

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

# upload dump script from previous content - rewrite cleaner dump
dump = Path(__file__).with_name("_server_dump_rolling_paths.py")
live = Path(__file__).with_name("_nomad_live_camera.py")

sftp = client.open_sftp()
if live.exists():
    sftp.put(str(live), "/root/nomad_test/nomad_live_camera.py")
sftp.close()

cmd = r"""
export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
source /root/nomad_test/.venv/bin/activate
pip install 'huggingface_hub==0.16.4' -i https://pypi.tuna.tsinghua.edu.cn/simple -q
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')"
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=180)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[-2000:])
print("EXIT", stdout.channel.recv_exit_status())
client.close()
