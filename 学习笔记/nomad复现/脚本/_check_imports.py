# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
source /root/nomad_test/.venv/bin/activate
pip show diffusion_policy vint_train | sed -n '1,12p'
echo ---
python -c "import sys; print(sys.path[:5])"
python -c "import diffusion_policy; print(diffusion_policy.__file__)" 2>&1
python -c "import vint_train; print(vint_train.__file__)" 2>&1
ls /root/nomad_test/diffusion_policy-main/diffusion_policy | head
# check editable links
ls /root/nomad_test/.venv/lib/python3.10/site-packages/*diffusion* /root/nomad_test/.venv/lib/python3.10/site-packages/*vint* 2>/dev/null
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace"))
client.close()
