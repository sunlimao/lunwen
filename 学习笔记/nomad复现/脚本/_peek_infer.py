# -*- coding: utf-8 -*-
"""Fetch explore.py inference-related snippets for smoke test."""
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
wc -l /root/nomad_test/visualnav-transformer-main/deployment/src/explore.py
# key inference sections
grep -n "def \|diffusion\|goal_mask\|get_action\|transform\|context\|noise\|sample\|waypoint\|nomad" /root/nomad_test/visualnav-transformer-main/deployment/src/explore.py | head -80
echo =====UTILS=====
grep -n "def \|transform\|to_numpy\|IMAGE\|resize" /root/nomad_test/visualnav-transformer-main/deployment/src/utils.py | head -60
echo =====NOMAD_YAML_FULL=====
cat /root/nomad_test/visualnav-transformer-main/train/config/nomad.yaml
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
client.close()
