# -*- coding: utf-8 -*-
import paramiko
from pathlib import Path

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"
LOCAL = Path(__file__).with_name("_smoke_test_nomad.py")
REMOTE = "/root/nomad_test/smoke_test_nomad.py"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)
sftp = client.open_sftp()
sftp.put(str(LOCAL), REMOTE)
sftp.chmod(REMOTE, 0o755)
sftp.close()
print("uploaded", REMOTE)

cmd = (
    "source /root/nomad_test/.venv/bin/activate && "
    "cd /root/nomad_test && "
    "python smoke_test_nomad.py --num-samples 1"
)
stdin, stdout, stderr = client.exec_command(cmd, timeout=300)
print(stdout.read().decode("utf-8", errors="replace"))
err = stderr.read().decode("utf-8", errors="replace")
if err.strip():
    print("STDERR:", err[-4000:])
print("EXIT:", stdout.channel.recv_exit_status())
client.close()
