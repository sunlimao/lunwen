# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
source /root/nomad_test/.venv/bin/activate
# diffusers==0.11.1 需要旧版 huggingface_hub（含 HfFolder）
pip install 'huggingface_hub==0.16.4' -i https://pypi.tuna.tsinghua.edu.cn/simple
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')"
python -c "from vint_train.training.train_utils import get_action; print('get_action_ok')"
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=180)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[-3000:])
print("EXIT:", stdout.channel.recv_exit_status())
client.close()
