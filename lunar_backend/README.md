# LUNAR 后端服务

> 如果你想看“整个项目从零到启动前后端”的完整顺序，请先看仓库根目录的 [README.md](../README.md)。本文件只展开后端部分。

## 1. 项目说明

该目录提供 LunarSystem 的后端能力，当前核心目标是把 LUNAR 遗忘实验做成可创建、可执行、可追踪、可评估、可推理的完整闭环。

当前后端已覆盖以下主链路：

- 模型登记与查询（基座模型 + 训练产物模型）
- 实验创建与训练执行
- 训练期间实时日志推送（Redis Pub/Sub + WebSocket）
- 评估创建与评估执行
- 评估期间实时日志推送（Redis Pub/Sub + WebSocket）
- 评估结果拆分存储（forget / retained / factual）
- 训练产物模型的流式推理（NDJSON）

当前后端采用：

- FastAPI（HTTP / WebSocket）
- SQLAlchemy + PostgreSQL
- Alembic
- Redis（训练/评估实时事件流）
- Transformers + PyTorch

说明：

- 当前代码已不包含“用户注册/登录/JWT”的业务实现。
- 当前代码已不包含 Celery worker 任务调度；训练与评估由 API 直接触发执行。

## 2. 当前目录结构

```text
lunar_backend/
├── .env.example                 # 环境变量模板
├── alembic.ini                  # Alembic 配置
├── README.md
├── requirements.txt
├── alembic/
│   ├── env.py
│   └── versions/
│       └── init.py
├── app/
│   ├── main.py                  # FastAPI 入口
│   ├── api/                     # model / experiment / evaluation / inference
│   ├── core/                    # setting、logging、redis
│   ├── db/                      # session 与 init_db
│   ├── models/                  # ORM + Pydantic Schema
│   └── services/                # run_forget / run_eval / run_infer
├── dataset/                     # 评估与训练数据
├── models_finetune/             # 基座模型目录
├── models_lunar/                # 训练产物目录
└── logs/
```

关键文件说明：

- `app/main.py`：应用入口、路由挂载、CORS、生命周期初始化
- `app/core/setting.py`：统一读取 `.env`，构造数据库连接等配置
- `app/db/session.py`：SQLAlchemy Engine 与 Session 管理
- `app/db/init_db.py`：启动时自动写入基座模型种子（幂等）
- `app/models/database.py`：`models`、`experiments`、`evaluations`、`evaluation_results`
- `app/models/schemas.py`：实验/评估/推理请求模型
- `app/api/model.py`：模型查询接口
- `app/api/experiment.py`：实验创建、训练执行、训练流
- `app/api/evaluation.py`：评估创建、评估执行、评估流、评估结果查询
- `app/api/inference.py`：NDJSON 流式推理接口
- `app/services/run_lunar.py`：训练、评估、推理核心实现

## 3. 环境要求

建议环境：

- Python 3.11+（当前项目可在 3.12 运行）
- PostgreSQL 14+
- Redis 6+
- 可选 CUDA 环境

安装依赖：

```bash
cd lunar_backend
python -m venv .venv
source .venv/bin/activate
.venv/bin/pip install -r requirements.txt
```

`requirements.txt` 中核心依赖包含：

- `fastapi`, `uvicorn[standard]`
- `SQLAlchemy`, `psycopg2-binary`, `alembic`
- `pydantic`, `pydantic-settings`
- `transformers`, `torch`, `numpy`, `scikit-learn`
- `redis`

## 4. 环境变量配置

先复制模板：

```bash
cp .env.example .env
```

推荐至少检查：

```env
APP_ENV=development
DEBUG=true
HOST=0.0.0.0
PORT=8000
API_PREFIX=/api

POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=123456
POSTGRES_DB=lunar_db

REDIS_URL=redis://localhost:6379/0

MODELS_FINETUNE_DIR=models_finetune
MODELS_LUNAR_DIR=models_lunar
DATASET_DIR=dataset
LOG_DIR=logs

INITIAL_FINETUNE_MODELS_FILE=app/db/seeds/initial_finetune_models.json
```

说明：

- 当前项目默认 API 前缀是 `/api`（不是 `/api/v1`）。
- `DATABASE_URL` 可不填；若不填会自动用 PG 分项拼接。
- `CORS_ORIGINS` 支持逗号分隔字符串。

## 5. 数据库与基础服务准备

### 5.1 启动 PostgreSQL

确保 PostgreSQL 已启动并存在目标数据库。

示例：

```sql
CREATE USER postgres WITH PASSWORD '123456';
CREATE DATABASE lunar_db OWNER postgres;
```

### 5.2 执行迁移

```bash
cd lunar_backend
source .venv/bin/activate
alembic upgrade head
```

当前 Alembic 迁移创建以下核心表：

- `models`
- `experiments`
- `evaluations`
- `evaluation_results`

### 5.2.1 初始化已有 finetune 模型

`app/db/init_db.py` 会在后端启动时自动读取 `app/db/seeds/initial_finetune_models.json` 并幂等写入 `models` 表。

如果要手动触发：

```bash
cd lunar_backend
source .venv/bin/activate
.venv/bin/python -c "from app.db.init_db import init_db; init_db()"
```

### 5.3 启动 Redis

```bash
redis-server --daemonize yes
```

或使用系统服务方式启动。

## 6. 启动方式

当前后端仅需启动 FastAPI（Redis 另启）：

```bash
cd lunar_backend
source .venv/bin/activate
.venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

说明：

- 当前代码没有 `/api/v1/health` 健康检查路由。
- 根路由 `/` 会返回版本和 docs 入口信息。

## 7. 业务流程说明

后端当前业务流程如下：

1. 前端查询模型列表（含种子基座模型）
2. 创建实验记录（`/api/experiment/create`）
3. 启动训练（`/api/experiment/train`）
4. 训练期间通过 Redis 频道 `training:{experiment_id}` 推送日志
5. 训练完成后写入训练产物模型（`model_type=lunar`）并回填实验
6. 创建评估记录（`/api/evaluation/create`）
7. 启动评估（`/api/evaluation/evaluate`）
8. 评估期间通过 Redis 频道 `evaluation:{evaluation_id}` 推送日志
9. 评估结果写入 `evaluation_results` 三条记录
10. 前端通过 `/api/inference/infer` 做训练产物流式问答
