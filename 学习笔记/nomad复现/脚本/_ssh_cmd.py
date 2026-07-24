# -*- coding: utf-8 -*-
import paramiko
import sys

HOST = "183.147.142.40"
PORT = 30788
USER = "root"
PASSWORD = "yghjgx87"

cmd = sys.argv[1] if len(sys.argv) > 1 else "echo hi"
timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 120

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=30)
stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
out = stdout.read().decode("utf-8", errors="replace")
err = stderr.read().decode("utf-8", errors="replace")
code = stdout.channel.recv_exit_status()
print(out)
if err.strip():
    print("STDERR:", err)
print("EXIT:", code)
client.close()
