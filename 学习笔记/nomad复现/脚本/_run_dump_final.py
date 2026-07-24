# -*- coding: utf-8 -*-
import paramiko
from pathlib import Path

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("183.147.142.40", port=30788, username="root", password="yghjgx87", timeout=30)

cmd = r"""
set -e
export PIP_CONFIG_FILE=/root/nomad_test/.pip/pip.conf
source /root/nomad_test/.venv/bin/activate
# 国内源，无需翻墙
pip install wandb -i https://pypi.tuna.tsinghua.edu.cn/simple -q
cd /root/nomad_test
python dump_rolling_paths.py
echo '==== RESULTS ===='
ls -lah runs/rolling_path_results/
echo '==== MD HEAD ===='
head -80 runs/rolling_path_results/path_results.md
"""
stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
out = stdout.read().decode("utf-8", errors="replace")
err = stderr.read().decode("utf-8", errors="replace")
print(out)
if err.strip():
    print("STDERR:", err[-4000:])
code = stdout.channel.recv_exit_status()
print("EXIT", code)

if code == 0:
    local = Path(r"d:\华东师范大学\无人系统\论文\学习笔记\NoMaD路径结果")
    local.mkdir(exist_ok=True)
    sftp = client.open_sftp()
    remote = "/root/nomad_test/runs/rolling_path_results"
    for name in [
        "path_results.md",
        "path_results.json",
        "preview_goal_conditioned.jpg",
        "preview_undirected.jpg",
        "actions_goal_conditioned.npy",
        "actions_undirected.npy",
    ]:
        try:
            sftp.get(f"{remote}/{name}", str(local / name))
            print("downloaded", name)
        except Exception as e:
            print("skip", name, e)
    sftp.close()

client.close()
