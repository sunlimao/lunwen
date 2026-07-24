# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
echo '=== files ==='
ls -lah /root/nomad_test/*.py 2>/dev/null
ls -lah /root/nomad_test/runs/rolling_path_results/ 2>/dev/null || echo no_results_yet
ls -lah /root/nomad_test/visualnav-transformer-main/deployment/model_weights/nomad.pth
echo '=== venv torch ==='
source /root/nomad_test/.venv/bin/activate
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')" 2>&1 | tail -5
echo '=== rolling images ==='
ls /root/nomad_test/nomad_rolling_test_v1/full_context/*.png | wc -l
ls /root/nomad_test/nomad_rolling_test_v1/goal.png
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[-1500:])
client.close()
