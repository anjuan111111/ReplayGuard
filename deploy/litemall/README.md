# litemall 独立被测环境（Docker Compose 方案）

当前主机没有 Docker，ReplayGuard 的 M1 独立环境由 VirtualBox 虚拟机 `replayguard-test` 提供（见 `deploy/README.md`）。
本目录用于在具备 Docker 的干净环境中用 Compose 复现同一套独立环境。

## 需要准备的本地文件（均不入库）

1. `deploy/litemall/litemall.jar`：由 litemall 源码构建得到
   `litemall-all/target/litemall-all-0.1.0-exec.jar`，可复制到本目录并改名为 `litemall.jar`。
2. `deploy/litemall/sql/01-litemall.sql`：按 litemall 官方 docker 说明拼接三份 SQL：

```bash
cat litemall_schema.sql > 01-litemall.sql
cat litemall_table.sql >> 01-litemall.sql
cat litemall_data.sql >> 01-litemall.sql
```

## 启动

```bash
cp deploy/.env.example deploy/.env
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d --build
```

启动后：

- litemall API：http://127.0.0.1:18080
- 平台 MySQL：127.0.0.1:13306（库 `replayguard`，账号 `replayguard`）

后台管理与 H5 静态站点需另行构建 litemall-admin / litemall-vue 后挂载到 nginx（后续里程碑按需补充）。
