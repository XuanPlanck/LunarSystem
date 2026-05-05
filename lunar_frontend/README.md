# LUNAR 可视化前端

> 如果你想看“整个项目应该如何启动”的完整顺序，请先看仓库根目录的 [README.md](../README.md)。本文件只展开前端部分。

## 1. 项目说明

该目录是 LunarSystem 的前端应用，目标不是展示静态页面，而是把“实验创建 -> 训练执行 -> 评估验证 -> 模型对话”的完整流程可视化。

当前前端覆盖以下核心能力：

- 模型、数据集、训练参数可视化配置
- 训练实时日志展示与阶段状态反馈
- 评估配置列表与结果分组展示
- 实验列表筛选、状态标记与耗时显示
- 训练产物模型的聊天式流式推理
- 方法论与数据语义页面说明

当前核心页面：

- 首页（`Home.vue`）
- 技术方法页（`TechMethod.vue`）
- 数据集页（`Datasets.vue`）
- 模型页（`Models.vue`）
- 训练工作台（`Training.vue`）
- 评估页（`Evaluation.vue`）
- 实验列表页（`Experiments.vue`）
- 推理对话页（`Inference.vue`）

## 2. 技术栈

- Vue 3
- Vite 5
- Element Plus
- Vue Router 4
- Axios
- ECharts
- Three.js
- Sass / SCSS
- KaTeX（技术方法公式渲染）

说明：

- 图表主要由 ECharts 驱动。
- 推理对话采用 NDJSON 流式读取。
- 当前接口默认前缀是 `/api`（不是 `/api/v1`）。

## 3. 当前目录结构

```text
lunar_frontend/
├── index.html
├── package.json
├── package-lock.json
├── vite.config.js
├── README.md
└── src/
    ├── App.vue
    ├── main.js
    ├── api/                     # 接口封装（model/experiment/evaluation/inference）
    ├── components/              # 头部、布局、侧边栏、可视化组件
    ├── router/                  # 页面路由
    ├── store/                   # 固定模型/数据集与工具函数
    ├── styles/                  # 全局样式与变量
    └── views/                   # 页面视图
```

关键文件说明：

- `src/router/index.js`：页面路由定义
- `src/api/index.js`：Axios 实例与统一错误处理
- `src/api/experiments.js`：实验 API 与训练 WebSocket
- `src/api/evaluation.js`：评估 API 与评估 WebSocket
- `src/api/inference.js`：NDJSON 流式推理客户端
- `src/views/Training.vue`：交互式遗忘工作台
- `src/views/Evaluation.vue`：评估配置与结果分离展示
- `src/views/Inference.vue`：聊天式流式推理界面

## 4. 运行要求

- Node.js 18+
- npm 9+
- 后端服务已启动（默认 `http://localhost:8000`）

安装依赖：

```bash
cd lunar_frontend
npm install
```

## 5. 本地开发启动

### 5.1 启动开发服务器

```bash
cd lunar_frontend
npm run dev
```

默认开发地址：

```text
http://localhost:5173
```

### 5.2 构建生产版本

```bash
cd lunar_frontend
npm run build
```

### 5.3 预览构建结果

```bash
npm run serve
```

## 6. 与后端的连接方式

Axios 默认配置位于 `src/api/index.js`：

- `baseURL` 默认使用 `VITE_API_BASE_URL`
- 若未显式设置，默认使用 `/api`

Vite 代理（`vite.config.js`）：

```js
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
    ws: true,
  },
}
```

说明：

- 普通 REST 请求会被代理到后端
- 训练/评估 WebSocket 连接也会被代理

远程联调可创建 `.env.development`：

```env
VITE_API_BASE_URL=http://your-host:8000/api
```

## 7. 页面与功能说明

### 7.1 路由一览

当前路由：

- `/`：首页
- `/tech`：技术方法
- `/training`：训练工作台
- `/datasets`：数据集资源
- `/models`：模型管理
- `/evaluation`：评估结果
- `/experiments`：实验列表
- `/inference`：模型对话

说明：

- 当前前端没有登录守卫逻辑。
- 未匹配路径会重定向到 `/`。

### 7.2 训练工作台（Training.vue）

核心能力：

- 选择基座模型并自动填充数据集与默认参数
- 创建实验与启动训练
- 通过 WebSocket 接收训练日志
- 展示训练状态、阶段与输出模型信息
- 创建并运行评估，联动查看结果
- 在同页对训练后模型发起推理

### 7.3 评估页（Evaluation.vue）

关键改动（当前实现）：

- 列表只展示评估配置记录
- 选中一条配置后，再请求并展示该配置的三类结果：
  - forget
  - retained
  - factual

### 7.4 实验列表页（Experiments.vue）

- 状态筛选与关键字搜索
- 状态标签颜色区分（pending/running/completed/failed）
- 耗时按时间字段动态计算（运行中实时刷新）

### 7.5 模型页（Models.vue）

- 展示固定基座模型介绍（前端预置）
- 展示训练产物模型（`model_type=lunar`）

### 7.6 数据集页（Datasets.vue）

- 展示 PISTOL 数据说明
- 展示基线方法与实验语义
- 展示当前前端内置数据集

### 7.7 推理页（Inference.vue）

- 聊天样式布局（用户右侧、模型左侧）
- 输入区固定底部
- 流式显示模型输出（逐 token 增量）

## 8. 实时数据与流式协议

### 8.1 训练 WebSocket

连接示例：

```text
ws://localhost:5173/api/experiment/ws/train?experiment_id={id}
```

前端主要消费：

- `event`
- `status`
- `message`
- `error_message`

### 8.2 评估 WebSocket

连接示例：

```text
ws://localhost:5173/api/evaluation/ws/evaluate?evaluation_id={id}
```

前端主要消费：

- `event`
- `stage`
- `message`
- `progress_ratio`

### 8.3 推理 NDJSON 流

接口：

```text
POST /api/inference/infer
```

事件类型：

- `start`
- `delta`
- `done`
- `error`

## 9. 典型使用流程

建议按以下顺序操作：

1. 进入 `/training` 选择模型并创建实验
2. 启动训练并观察实时日志
3. 训练完成后直接创建并启动评估
4. 进入 `/evaluation` 查看配置与结果分组
5. 进入 `/inference` 做聊天式流式验证
6. 进入 `/experiments` 回看历史实验

## 10. 构建与验证

```bash
cd lunar_frontend
npm run build
```

构建通过后生成 `dist/`。

## 11. 常见问题

### 11.1 页面能打开但请求失败

请检查：

- 后端是否运行在 8000 端口
- `VITE_API_BASE_URL` 是否正确
- 浏览器网络面板是否出现 CORS 或代理错误

### 11.2 训练/评估无实时更新

请检查：

- Redis 是否启动
- WebSocket URL 参数是否正确
- Vite 代理是否启用了 `ws: true`

### 11.3 推理失败

请检查：

- 目标模型 ID 是否存在
- 模型路径是否可读
- NDJSON 是否返回 `error` 事件

### 11.4 构建体积告警

当前依赖包含 Element Plus、ECharts、Three.js，生产构建出现 chunk size warning 属于常见现象，不影响构建成功。

## 12. 与后端联调建议

推荐联调顺序：

1. 启动 PostgreSQL
2. 启动 Redis
3. 启动后端 FastAPI
4. 启动前端 Vite

随后按“模型查询 -> 创建实验 -> 启动训练 -> 创建评估 -> 运行评估 -> 推理验证”逐步联调。