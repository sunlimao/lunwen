# -*- coding: utf-8 -*-
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
echo '=== tree ==='
find /root/nomad_test/nomad_rolling_test_v1 -maxdepth 3 \( -type d -o -type f \) | head -80
echo '=== counts ==='
find /root/nomad_test/nomad_rolling_test_v1 -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.jpeg' \) | wc -l
echo '=== sample paths ==='
find /root/nomad_test/nomad_rolling_test_v1 -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.jpeg' \) | head -40
echo '=== full_context ==='
ls -lah /root/nomad_test/nomad_rolling_test_v1/full_context/ 2>/dev/null | head -30
echo '=== goal ==='
ls -lah /root/nomad_test/nomad_rolling_test_v1/goal.png 2>/dev/null
echo '=== metadata ==='
cat /root/nomad_test/nomad_rolling_test_v1/metadata.yaml 2>/dev/null
echo '=== motion_summary ==='
cat /root/nomad_test/nomad_rolling_test_v1/motion_summary.txt 2>/dev/null
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=60)
print(stdout.read().decode("utf-8", errors="replace"))
print(stderr.read().decode("utf-8", errors="replace")[:1000])
client.close()
