# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
source /root/nomad_test/.venv/bin/activate
cat /root/nomad_test/.venv/lib/python3.10/site-packages/__editable__.diffusion_policy-0.0.0.pth
echo ---
cat /root/nomad_test/.venv/lib/python3.10/site-packages/diffusion_policy-0.0.0.dist-info/direct_url.json
echo ---
ls /root/nomad_test/diffusion_policy-main/ | head
# force reinstall editable with PYTHONPATH fallback
cd /root/nomad_test
pip install -e diffusion_policy-main/ --no-deps -v 2>&1 | tail -40
echo ---
python -c "import diffusion_policy; print(diffusion_policy.__file__)" 2>&1
# fallback: add path permanently via .pth
echo /root/nomad_test/diffusion_policy-main > /root/nomad_test/.venv/lib/python3.10/site-packages/zz_diffusion_policy_path.pth
python -c "import diffusion_policy; print('ok', diffusion_policy.__file__)" 2>&1
python -c "from diffusion_policy.model.diffusion.conditional_unet1d import ConditionalUnet1D; print('unet_ok')" 2>&1
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[:2000])
client.close()
