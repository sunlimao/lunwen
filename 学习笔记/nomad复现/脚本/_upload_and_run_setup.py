# -*- coding: utf-8 -*-
"""Upload setup script, free pip cache (with note), restart setup."""
import paramiko
from pathlib import Path

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"
LOCAL_SCRIPT = Path(__file__).with_name("_server_setup_nomad.sh")
REMOTE_SCRIPT = "/root/nomad_test/setup_nomad.sh"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)

sftp = client.open_sftp()
sftp.put(str(LOCAL_SCRIPT), REMOTE_SCRIPT)
sftp.chmod(REMOTE_SCRIPT, 0o755)
sftp.close()
print("uploaded setup script")

# 1) 停掉错误的 pip
# 2) 清理 /root/.cache/pip —— 在 nomad_test 外，但只是 pip 缓存，释放系统盘
#    影响：其它项目若用同一 pip 缓存需重新下载；不改其它 conda/代码
cmd = r"""
pkill -f '/root/nomad_test/.venv/bin/pip' 2>/dev/null || true
pkill -f '/root/nomad_test/setup_nomad.sh' 2>/dev/null || true
sleep 2
echo 'disk before:'; df -h / | tail -1
du -sh /root/.cache/pip 2>/dev/null || true
rm -rf /root/.cache/pip /tmp/pip-* 2>/dev/null || true
echo 'disk after cache clean:'; df -h / | tail -1
nohup bash /root/nomad_test/setup_nomad.sh > /root/nomad_test/logs/nohup_out.log 2>&1 &
echo PID=$!
sleep 5
ps aux | grep -E 'setup_nomad|venv/bin/pip' | grep -v grep | head -5
echo '--- nohup ---'
tail -30 /root/nomad_test/logs/nohup_out.log
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
print(stdout.read().decode("utf-8", errors="replace"))
err = stderr.read().decode("utf-8", errors="replace")
if err.strip():
    print("STDERR:", err)
client.close()
