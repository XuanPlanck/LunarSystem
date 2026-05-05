# LunarSystem

LunarSystem 是一个围绕 LUNAR（Large Language Model Unlearning via Activation Redirection）方法构建的端到端实验平台。

项目目标不是只“跑一次训练”，而是把整条链路做成可复现、可观察、可对比：

- 选择基座模型与数据集
- 创建实验并执行遗忘训练
- 实时查看训练/评估事件流
- 查看评估结果（forget/retained/factual）
- 用训练产物模型做流式对话验证

---

## 1. 仓库结构

```text
LunarSystem/
├── README.md
├── lunar_backend/               # FastAPI + SQLAlchemy + Alembic + Redis + PyTorch
│   ├── app/
│   ├── alembic/
│   ├── requirements.txt
│   └── README.md
└── lunar_frontend/              # Vue3 + Vite + Element Plus
    ├── src/
    ├── package.json
    └── README.md
```

子项目文档：

- 后端文档：lunar_backend/README.md
- 前端文档：lunar_frontend/README.md

---

## 2. 技术栈

### 后端

- FastAPI
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- Redis（训练/评估事件流 Pub/Sub）
- PyTorch + Transformers

### 前端

- Vue 3（Composition API）
- Vite
- Element Plus
- Axios
- ECharts
- Three.js
- SCSS

---

## 3. 运行前准备

建议环境：

- Python 3.11+（当前项目也可在 3.12 上运行）
- Node.js 18+
- npm 9+
- PostgreSQL 14+
- Redis 6+

> 说明：本项目训练与评估会调用本地模型，建议准备可用的 GPU/CUDA 环境；CPU 也可运行，但会更慢。

---

## 4. 一次性初始化（首次）

### 4.1 后端环境

```bash
cd lunar_backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

按本机环境修改 `lunar_backend/.env`（至少检查 PostgreSQL 与 Redis）。

### 4.2 数据库初始化

确保 PostgreSQL 服务已启动并已创建数据库（默认是 `lunar_db`）。

执行迁移：

```bash
cd lunar_backend
source .venv/bin/activate
alembic upgrade head
```

### 4.3 前端依赖

```bash
cd lunar_frontend
npm install
```

---

## 5. 日常启动顺序

建议使用 3 个终端：

### 终端 A：后端 API

```bash
cd lunar_backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端接口文档：

- http://localhost:8000/api/docs

### 终端 B：前端

```bash
cd lunar_frontend
npm run dev
```

前端地址：

- http://localhost:5173

### 终端 C：Redis（如果尚未运行）

```bash
redis-server
```

> 说明：当前训练和评估进度推送依赖 Redis Pub/Sub；若 Redis 不可用，页面的实时事件流会异常。

---

## 6. 核心业务流程（建议体验）

1. 打开前端训练页，选择基座模型与数据集
2. 创建实验并启动训练
3. 在训练页观察实时日志与状态变化
4. 训练完成后创建评估并运行评估
5. 在评估页查看三类评估结果（forget / retained / factual）
6. 在推理页对训练产物模型发起流式问答

---

## 7. 当前接口前缀说明

本项目当前后端 API 前缀为：

- `/api`

示例：

- `/api/model/get_all`
- `/api/experiment/create`
- `/api/evaluation/results`
- `/api/inference/infer`

WebSocket 示例：

- `/api/experiment/ws/train?experiment_id=...`
- `/api/evaluation/ws/evaluate?evaluation_id=...`

---

## 8. 常见问题

### 8.1 前端能打开，但训练无法实时更新

排查顺序：

1. Redis 是否启动
2. 后端日志是否有 Redis 连接错误
3. 浏览器网络面板中 WebSocket 是否连接成功

### 8.2 创建评估失败

常见原因：

- 训练未完成（评估依赖 `trained_model_id`）
- 数据库迁移未执行到最新版本
- 模型路径无效或文件不完整

### 8.3 推理返回空或报错

排查顺序：

1. 模型目录是否存在且可读
2. 训练产物是否完整保存（权重 + tokenizer + config）
3. 查看后端 `/api/inference/infer` 响应中的 NDJSON `error` 事件

---

## 9. 开发建议

- 修改数据库模型后，先更新 Alembic 迁移再改 API
- 前端 API 调用统一放在 `src/api/`，避免在页面中直接写 URL
- 训练与评估属于长任务，调用端请设置超时为 0 或显式长超时

---

## 10. 许可证与学术说明

本仓库用于工程复现与研究演示。使用 LUNAR 方法与相关模型权重时，请遵循各自上游许可协议和合规要求。

---

## 11. 模块职责总览

### 11.1 后端模块（lunar_backend/app）

- `app/main.py`
    - FastAPI 入口
    - 路由挂载（`/api/model`、`/api/experiment`、`/api/evaluation`、`/api/inference`）
    - 启动时创建目录并调用 `init_db()` 做种子模型初始化
- `app/api/model.py`
    - 模型列表与单模型查询
- `app/api/experiment.py`
    - 创建实验、启动训练、查询实验、训练 WebSocket
    - 训练日志通过 Redis Pub/Sub 推送
- `app/api/evaluation.py`
    - 创建评估、执行评估、查询评估配置/结果、评估 WebSocket
    - 评估结果拆分为 `evaluation_results` 三类记录（forget/retained/factual）
- `app/api/inference.py`
    - 流式推理接口，返回 NDJSON（`start/delta/done/error`）
- `app/services/run_lunar.py`
    - 核心训练、评估、推理逻辑
    - 训练产物目录写入 `models_lunar/...`
- `app/models/schemas.py`
    - 请求参数校验（实验、评估、推理）
- `app/db/init_db.py`
    - 读取 `app/db/seeds/initial_finetune_models.json` 幂等写入基座模型

### 11.2 前端模块（lunar_frontend/src）

- `src/api/`
    - 所有后端请求统一封装
    - 对长任务调用设置合理超时与错误提示
- `src/views/Training.vue`
    - 实验创建、训练启动、训练日志、评估联动、训练后推理入口
- `src/views/Evaluation.vue`
    - 评估配置列表与结果详情分离展示
- `src/views/Experiments.vue`
    - 实验筛选、状态展示、耗时计算
- `src/views/Inference.vue`
    - 聊天式流式问答（用户右侧、模型左侧）
- `src/views/Models.vue`
    - 固定基座模型介绍 + 训练产物模型列表
- `src/views/Datasets.vue`
    - PISTOL 数据集说明、实验语义、基线方法说明

---

## 12. 数据与目录约定

后端默认目录（由 `settings` 控制）：

- `models_finetune/`：基座微调模型目录
- `models_lunar/`：训练产物模型目录
- `dataset/`：实验与评估使用的数据目录
- `logs/`：日志目录

训练产物命名规则（简化）：

- `{model_family}_{forget_edge}_layers_{layer_modified}_coeffs_{coeff_list}`

示例：

- `models_lunar/pistol_sample1/Qwen2.5-0.5B-Instruct/Qwen2.5-0.5B-Instruct_A_B_layers_13_coeffs_2_dot_0`

---

## 13. 端到端调用链（请求级）

### 13.1 训练链路

1. 前端 `POST /api/experiment/create`
2. 前端 `POST /api/experiment/train`
3. 后端运行 `run_forget`，训练完成后写入 `models` 表（`model_type=lunar`）
4. 训练事件经 Redis 发布到 `training:{experiment_id}`
5. 前端通过 `/api/experiment/ws/train?experiment_id=...` 持续接收状态

### 13.2 评估链路

1. 前端 `POST /api/evaluation/create`
2. 前端 `POST /api/evaluation/evaluate`
3. 后端运行 `run_eval`，写入 `evaluation_results`
4. 评估事件经 Redis 发布到 `evaluation:{evaluation_id}`
5. 前端读取：
     - 配置：`GET /api/evaluation/get`
     - 结果：`GET /api/evaluation/results`

### 13.3 推理链路

1. 前端 `POST /api/inference/infer`
2. 后端按 NDJSON 流式回传：
     - `{"type":"start"}`
     - `{"type":"delta"}`（多次）
     - `{"type":"done"}` 或 `{"type":"error"}`

---

## 14. 开发检查清单（推荐）

每次改动后建议执行：

### 14.1 后端检查

```bash
cd lunar_backend
source .venv/bin/activate
python -c "import app.main; print('backend import ok')"
alembic current
```

### 14.2 前端检查

```bash
cd lunar_frontend
npm run build
```

### 14.3 接口冒烟

```bash
curl http://127.0.0.1:8000/api/docs
curl http://127.0.0.1:8000/
```

---

## 15. 典型问题与定位方法（详细）

### 15.1 训练完成但评估模型下拉为空

优先检查：

1. 训练接口是否成功返回 `model_type=lunar`
2. `models` 表是否新增了训练产物记录
3. 前端是否刷新了模型列表（Training 页训练完成后应刷新）

### 15.2 创建评估时报“实验不存在”

评估逻辑通过 `Experiment.trained_model_id == Evaluation.model_id` 回查实验。
如果 `evaluation.model_id` 选的是基座模型而不是训练产物模型，会触发此错误。

### 15.3 推理失败但日志只有 ROLLBACK

`ROLLBACK` 在 SQLAlchemy 会话结束时是常见现象，不等同于业务失败。
应优先看推理接口返回的 NDJSON `error` 事件内容。

### 15.4 WebSocket 连不上

优先检查：

1. Redis 是否运行
2. `REDIS_URL` 是否正确
3. Vite 代理是否启用 `ws: true`
4. 查询参数是否包含 `experiment_id/evaluation_id`

---

## 16. 后续文档建议

为了进一步提升可维护性，建议后续补充：

- API 示例文档（每个接口附请求/响应样例）
- 数据库 ER 图（models/experiments/evaluations/evaluation_results）
- 训练参数手册（`layer_modified`、`coeff_list`、`use_harmful`、`use_unverified`）
- 常见部署方案（单机开发/内网服务/GPU 服务器）