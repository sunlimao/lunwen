# -*- coding: utf-8 -*-
import paramiko
from pathlib import Path
import time

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"
LOCAL_SCRIPT = Path(__file__).with_name("_server_setup_nomad.sh")

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)

# upload latest script
sftp = client.open_sftp()
sftp.put(str(LOCAL_SCRIPT), "/root/nomad_test/setup_nomad.sh")
sftp.chmod("/root/nomad_test/setup_nomad.sh", 0o755)
sftp.close()
print("1) script uploaded")

def run(cmd, timeout=180):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    code = stdout.channel.recv_exit_status()
    return code, out, err

# stop our jobs only
code, out, err = run(
    "pkill -f '/root/nomad_test/.venv/bin/gdown' || true; "
    "pkill -f '/root/nomad_test/.venv/bin/pip' || true; "
    "pkill -f '/root/nomad_test/setup_nomad.sh' || true; "
    "sleep 2; "
    "ps aux | grep '/root/nomad_test' | grep -v grep || echo 'nomad_test processes cleared'"
)
print("2) kill:\n", out)

# free disk: pip cache is outside nomad_test but only cache
code, out, err = run(
    "echo BEFORE; df -h / | tail -1; "
    "du -sh /root/.cache/pip /root/nomad_test/.venv 2>/dev/null; "
    "rm -rf /root/.cache/pip /tmp/pip-* /root/nomad_test/.venv; "
    "echo AFTER; df -h / | tail -1"
)
print("3) clean:\n", out)
if err.strip():
    print("stderr", err)

# start setup detached via setsid so it survives
code, out, err = run(
    "mkdir -p /root/nomad_test/logs; "
    "rm -f /root/nomad_test/logs/setup_done.flag; "
    "setsid bash /root/nomad_test/setup_nomad.sh </dev/null "
    ">/root/nomad_test/logs/nohup_out.log 2>&1 & "
    "echo STARTED; sleep 6; "
    "ps aux | grep setup_nomad | grep -v grep; "
    "echo '---log---'; "
    "tail -50 /root/nomad_test/logs/nohup_out.log"
)
print("4) start:\n", out)
if err.strip():
    print("stderr", err)

client.close()
print("done")
