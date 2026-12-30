# ReplayGuard · 接口流量录制回放平台

ReplayGuard 是一个面向接口回归测试的本地 Web 平台：把被测系统（litemall）的真实操作流量录制下来，转换为可管理的 YAML 接口用例，按顺序触发回放，对响应做结构化差异对比并输出运行报告，形成 **录制 → 用例 → 回放 → 差异 → 报告** 的完整闭环。

项目计划与里程碑见 [docs/项目计划.md](docs/项目计划.md)。

## 当前进度

| 里程碑 | 时间 | 状态 |
| --- | --- | --- |
| M1 独立仓库、环境、FastAPI/Vue3 骨架 | 12/29–01/04 | ✅ 已完成（2026-12-29） |
| M2 数据模型、项目/环境 CRUD 与页面 | 01/05–01/11 | ⏳ 下一步 |
| M3 录制会话（mitmdump 子进程） | 01/12–01/18 | 待开始 |
| M4 流量转 YAML 用例 | 01/19–01/25 | 待开始 |
| M5 回放任务与 Worker | 01/26–02/01 | 待开始 |
| M6 JSON Diff、忽略规则、运行详情 | 02/02–02/08 | 待开始 |
| M7 第二条流程、测试补齐、CI、文档演示 | 02/09–02/15 | 待开始 |
| M8 打磨、最终演示、v1.0 | 02/16–02/22 | 待开始 |

## 技术栈

| 层 | 技术 |
| --- | --- |
| 后端 | Python 3.12、FastAPI、Uvicorn、SQLAlchemy 2、MySQL 8（PyMySQL） |
| 前端 | Vue 3、TypeScript、Vite、Element Plus、Vue Router |
| 录制 / 回放（M3–M5） | mitmproxy / mitmdump、requests、JSONPath |
| 测试与质量 | pytest、httpx（TestClient）、pytest-cov、ruff |

## 目录结构

```text
ReplayGuard/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口
│   │   ├── config.py         # 配置（读取仓库根目录 .env）
│   │   ├── database.py       # SQLAlchemy 引擎/会话与连通性检查
│   │   └── api/routes.py     # /api/health、/api/health/db、/api/system/info
│   ├── tests/                # pytest 测试
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/                 # Vue3 + Element Plus 管理界面
│   └── src/{views,router,styles}
├── deploy/                   # 独立环境配置与脚本
│   ├── docker-compose.yml    # Docker 方案（干净环境复现用）
│   ├── mysql/init/           # 平台库初始化 SQL
│   ├── litemall/             # litemall 镜像构建文件与说明
│   ├── vm/provision-vm.sh    # 独立 VM 内初始化库/账号脚本
│   └── scripts/              # vm_ctl.py、vm_ssh.py
├── docs/                     # 架构说明、里程碑记录、截图
└── start-*.cmd / stop-env.cmd / status-env.cmd
```

## 本地快速开始

环境要求：Python 3.12、Node.js 20+、VirtualBox（当前独立环境采用 VM 备份方案，见 [deploy/README.md](deploy/README.md)）。

1. **启动独立环境**（平台 MySQL + 被测 litemall）：

   ```bat
   start-env.cmd
   ```

   或 `python deploy/scripts/vm_ctl.py start`，`status-env.cmd` 查看状态。

2. **启动后端**：

   ```bat
   cd backend
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
   .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

   或直接运行 `start-backend.cmd`。接口文档：<http://127.0.0.1:8000/docs>。

3. **启动前端**：

   ```bat
   cd frontend
   npm install
   npm run dev
   ```

   或直接运行 `start-frontend.cmd`。首页：<http://127.0.0.1:5173>。

4. **运行检查**：

   ```bat
   cd backend
   .venv\Scripts\python.exe -m pytest -q
   .venv\Scripts\ruff.exe check app tests
   cd ..\frontend
   npm run build
   ```

> pip 小提示：若 pip 在解析索引缓存时卡住，使用 `--no-cache-dir`（本机已实测有效）。

## 当前独立环境地址（M1）

| 组件 | 地址 / 账号 |
| --- | --- |
| 平台后端 | <http://127.0.0.1:8000>（文档 <http://127.0.0.1:8000/docs>） |
| 平台前端 | <http://127.0.0.1:5173> |
| 平台 MySQL | `127.0.0.1:13306`，库 `replayguard`，账号 `replayguard`（密码见本地 `.env`，不入库） |
| litemall API | <http://127.0.0.1:18080> |
| litemall 后台 | <http://127.0.0.1:19527> |
| litemall H5 | <http://127.0.0.1:16255> |
| litemall 库 | `litemall_rg`，账号 `rg_litemall`（位于 ReplayGuard 独立 VM） |

密码等敏感信息仅保存在本机 `deploy/.env` / 虚拟机内，不进入仓库；`.env`、原始抓包与日志已在 `.gitignore` 中忽略。

## 配置

后端配置由 `backend/app/config.py`（pydantic-settings）读取：优先环境变量，其次仓库根目录 `.env`（从 [.env.example](.env.example) 复制并按本机环境填写）。真实密码与令牌只保存在本地 `.env`，不进入仓库。

## 文档

- [docs/项目计划.md](docs/项目计划.md)：项目目标、WBS、里程碑、质量与验收计划
- [docs/架构说明.md](docs/架构说明.md)：总体架构、模块划分、数据流与接口约定
- [docs/W1-M1-里程碑记录.md](docs/W1-M1-里程碑记录.md)：M1 完成项、验证证据、偏差与后续计划
- [deploy/README.md](deploy/README.md)：独立环境（VM / Docker Compose）说明与启停方式
