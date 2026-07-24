# -*- coding: utf-8 -*-
import paramiko
import time

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
source /root/nomad_test/.venv/bin/activate
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')" 2>&1
echo ---
ps aux | grep dump_rolling | grep -v grep || echo no_dump_proc
echo ---
tail -40 /root/nomad_test/logs/dump_paths.log 2>/dev/null || echo no_log
echo ---
ls -lah /root/nomad_test/runs/rolling_path_results/ 2>/dev/null || echo no_results
ls -lah /root/nomad_test/dump_rolling_paths.py /root/nomad_test/NoMaD手动跑测试照片.md 2>/dev/null
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[-2000:])
client.close()
