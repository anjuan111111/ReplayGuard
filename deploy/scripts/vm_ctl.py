"""ReplayGuard 独立测试虚拟机（replayguard-test）启停与状态检查。

用法:
    python deploy/scripts/vm_ctl.py start|stop|status

依赖: VirtualBox（VBoxManage）、paramiko（仅 stop 需要 SSH 关机）
环境变量: VBOXMANAGE、RG_VM_NAME、RG_VM_HOST、RG_VM_PORT、RG_VM_USER、RG_VM_PASSWORD
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request

VBOX = os.environ.get("VBOXMANAGE", r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe")
VM = os.environ.get("RG_VM_NAME", "replayguard-test")
HOST = os.environ.get("RG_VM_HOST", "127.0.0.1")
PORT = int(os.environ.get("RG_VM_PORT", "2223"))
USER = os.environ.get("RG_VM_USER", "ubuntu")
PASSWORD = os.environ.get("RG_VM_PASSWORD", "ubuntu")

HTTP_CHECKS = [
    ("litemall API", "http://127.0.0.1:18080/wx/home/index"),
    ("litemall 后台", "http://127.0.0.1:19527/"),
    ("litemall H5", "http://127.0.0.1:16255/"),
]


def vbox(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([VBOX, *args], capture_output=True, text=True, timeout=60)


def vm_state() -> str:
    result = vbox("showvminfo", VM, "--machinereadable")
    for line in result.stdout.splitlines():
        if line.startswith("VMState="):
            return line.split("=", 1)[1].strip('"')
    return "unknown"


def port_open(port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((HOST, port), timeout=timeout):
            return True
    except OSError:
        return False


def wait_port(port: int, seconds: int) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        if port_open(port):
            return True
        time.sleep(2)
    return False


def start() -> int:
    state = vm_state()
    if state != "running":
        print(f"[start] VM {VM} 当前状态 {state}，正在无界面启动...")
        result = vbox("startvm", VM, "--type", "headless")
        if result.returncode != 0:
            print(result.stdout + result.stderr)
            return result.returncode
    if not wait_port(PORT, 120):
        print(f"[start] 等待 SSH 端口 {HOST}:{PORT} 超时")
        return 1
    print(f"[start] VM {VM} 已启动，SSH {HOST}:{PORT}")
    print("  litemall API : http://127.0.0.1:18080")
    print("  litemall 后台: http://127.0.0.1:19527")
    print("  litemall H5  : http://127.0.0.1:16255")
    print("  平台 MySQL   : 127.0.0.1:13306（库 replayguard，账号 replayguard）")
    return 0


def stop() -> int:
    state = vm_state()
    if state == "poweroff":
        print(f"[stop] VM {VM} 已处于 poweroff")
        return 0
    try:
        import paramiko

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)
        client.exec_command("sudo poweroff", timeout=15)
        client.close()
        print("[stop] 已通过 SSH 发送 poweroff")
    except Exception as exc:  # noqa: BLE001
        print(f"[stop] SSH 关机失败（{exc}），回退为 VBoxManage savestate")
        result = vbox("controlvm", VM, "savestate")
        if result.returncode != 0:
            print(result.stdout + result.stderr)
    deadline = time.time() + 90
    while time.time() < deadline:
        if vm_state() == "poweroff":
            print(f"[stop] VM {VM} 已关闭")
            return 0
        time.sleep(2)
    print(f"[stop] 等待 VM {VM} 关闭超时（当前状态 {vm_state()}）")
    return 1


def status() -> int:
    print(f"VM {VM} 状态: {vm_state()}")
    print(f"SSH {HOST}:{PORT}: {'open' if port_open(PORT) else 'closed'}")
    ok = True
    for name, url in HTTP_CHECKS:
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                code = resp.status
        except Exception as exc:  # noqa: BLE001
            code = f"error: {exc}"
        good = code == 200
        ok = ok and good
        print(f"  {name}: {code}  ({url})")
    print("平台 MySQL: 127.0.0.1:13306", "open" if port_open(13306) else "closed")
    return 0 if ok else 1


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in {"start", "stop", "status"}:
        print(__doc__)
        return 2
    action = sys.argv[1]
    if action == "start":
        return start()
    if action == "stop":
        return stop()
    return status()


if __name__ == "__main__":
    raise SystemExit(main())
