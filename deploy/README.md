# ReplayGuard 独立环境部署说明

ReplayGuard 使用**独立于 api-tests** 的被测 litemall 与平台 MySQL。当前开发主机未安装 Docker（无管理员权限、无 WSL），因此 M1 实际运行采用项目计划允许的 **VirtualBox 独立 VM 备份方案**；同时保留 Docker Compose 配置用于干净环境复现。

## 方案 A（当前启用）：独立 VirtualBox VM `replayguard-test`

- 位置：`E:\ubuntu-vm\VMs\replayguard-test`
- 规格：4 vCPU / 4 GB 内存
- 来源：由基准镜像 `ubuntu-test` 克隆，独立磁盘与进程
- 名称：`replayguard-test`（NAT 端口映射见下表）

| 服务 | 虚拟机内端口 | 宿主映射端口 | 备注 |
| --- | --- | --- | --- |
| SSH | 22 | 2223 | ubuntu / ubuntu |
| litemall API | 8080 | 18080 | Spring Boot `litemall-all-0.1.0-exec.jar` |
| litemall 后台 | 9527 | 19527 | nginx 静态页 + `/admin` 反代到 8080 |
| litemall H5 | 6255 | 16255 | nginx 静态页 + `/wx` 反代到 8080 |
| MySQL | 3306 | 13306 | litemall 与平台共用实例、分库分账号 |

数据库与账号（均在 VM 内 MySQL 8.0.46）：

| 库 | 账号 | 密码（本地） | 用途 |
| --- | --- | --- | --- |
| `litemall_rg` | `rg_litemall` | 见本地 `deploy/.env`（不入库） | 被测 litemall（34 张表） |
| `replayguard` | `replayguard` | 见本地 `deploy/.env`（不入库） | ReplayGuard 平台库 |

### 启停与状态

在仓库根目录（需安装 `deploy/requirements.txt` 中的 paramiko 到运行脚本的 Python）：

```bat
start-env.cmd     :: 启动 VM（headless）并等待 SSH 端口
status-env.cmd    :: 查看 VM 状态、litemall 三个 HTTP 入口与 MySQL 端口
stop-env.cmd      :: 通过 SSH 正常关机
```

或直接：

```bash
python deploy/scripts/vm_ctl.py start|status|stop
```

在虚拟机内执行脚本：

```bash
python deploy/scripts/vm_ssh.py < deploy/vm/provision-vm.sh
```

`provision-vm.sh` 可重入地完成：创建 `litemall_rg`/`rg_litemall` 与 `replayguard`/`replayguard`；从旧 `litemall` 库复制数据（仅首次）；写入 systemd drop-in 让 litemall 指向独立库；重启并等待 API 200；删除旧库/旧账号。

### 重建独立 VM 的要点

1. 关闭基准 VM `ubuntu-test` 后用 `VBoxManage clonevm ubuntu-test --name replayguard-test --basefolder E:\ubuntu-vm\VMs --register --mode machine --options keepdisknames` 克隆；
2. 设置内存 4096 MB；
3. 设置 NAT 转发：`rg-ssh 2223->22`、`rg-api 18080->8080`、`rg-admin 19527->9527`、`rg-h5 16255->6255`、`rg-db 13306->3306`；
4. **重要**：克隆后 MAC 会变化，Ubuntu netplan 按旧 MAC 匹配会导致无网络。将克隆 VM MAC 还原为基准值（`VBoxManage modifyvm replayguard-test --macaddress1 080027EA050A`，NAT 模式下不冲突）后启动；
5. 启动后用 `vm_ssh.py` 执行 `provision-vm.sh`。

## 方案 B（备用，干净环境复现）：Docker Compose

需要准备本地文件（不入库，详见 `deploy/litemall/README.md`）：

- `deploy/litemall/litemall.jar`：litemall 可执行 jar；
- `deploy/litemall/sql/01-litemall.sql`：litemall schema + table + data SQL 拼接；
- `cp deploy/.env.example deploy/.env`。

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --build
```

该方案提供：`replayguard-platform-mysql`（宿主 13306）、`replayguard-litemall-mysql`（宿主 13307）、`replayguard-litemall-backend`（宿主 18080）。后台/H5 静态站点可按 `deploy/litemall/README.md` 另行挂载 nginx。

## 与 api-tests 的隔离

| 项 | api-tests 环境 | ReplayGuard 环境 |
| --- | --- | --- |
| 虚拟机 | `ubuntu-test` | `replayguard-test` |
| 宿主端口 | 2222 / 8080 / 9527 / 6255 / 3306 | 2223 / 18080 / 19527 / 16255 / 13306 |
| litemall 库/账号 | `litemall` / `litemall` | `litemall_rg` / `rg_litemall` |
| 平台库/账号 | — | `replayguard` / `replayguard` |

端口、库、账号、VM 磁盘均相互独立；仓库、venv 与依赖也完全分开（api-tests 使用独立 .venv）。
