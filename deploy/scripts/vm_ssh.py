"""通过 SSH 在 ReplayGuard 测试虚拟机中执行命令（stdin 传入脚本）。

用法:
    python deploy/scripts/vm_ssh.py < script.sh
环境变量: RG_VM_HOST(默认 127.0.0.1) RG_VM_PORT(默认 2223) RG_VM_USER(默认 ubuntu) RG_VM_PASSWORD(默认 ubuntu)
"""

import os
import sys

import paramiko

HOST = os.environ.get("RG_VM_HOST", "127.0.0.1")
PORT = int(os.environ.get("RG_VM_PORT", "2223"))
USER = os.environ.get("RG_VM_USER", "ubuntu")
PASSWORD = os.environ.get("RG_VM_PASSWORD", "ubuntu")


def main() -> int:
    command = sys.stdin.buffer.read().decode("utf-8")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=20, banner_timeout=30, auth_timeout=30)
    try:
        stdin, stdout, stderr = client.exec_command(command, timeout=1800)
        out = stdout.read().decode("utf-8", "replace")
        err = stderr.read().decode("utf-8", "replace")
        rc = stdout.channel.recv_exit_status()
    finally:
        client.close()
    sys.stdout.buffer.write(out.encode("utf-8", "replace"))
    if err.strip():
        sys.stdout.buffer.write(("\n--- stderr ---\n" + err).encode("utf-8", "replace"))
    sys.stdout.buffer.write(f"\nRC={rc}\n".encode("utf-8"))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
