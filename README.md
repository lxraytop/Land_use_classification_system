# Land_use_classification_system

土地利用语义分割分析平台

## 1. 项目概述

本项目是一个面向遥感影像场景的土地利用语义分割分析平台，采用前后端分离架构实现，当前已具备从数据准备、模型训练、单图推理，到结果展示、历史记录与平台化接口预留的完整工程骨架。

与早期“单一检测演示项目”不同，当前仓库已经演进为一个以 **SegFormer 土地利用语义分割** 为核心、同时向 **平台化管理能力** 扩展的综合系统，覆盖以下方向：

- 遥感图像单图语义分割分析
- 分割结果图、掩膜图、类别占比等可视化结果展示
- 用户认证、个人信息、历史记录等基础业务接口
- 数据集管理、训练任务、模型注册、推理历史等平台接口
- Docker、PostgreSQL、Redis、MinIO 等基础设施预留

> 说明：当前项目中仍保留部分历史命名，例如 `detection`、`DetectionService`、`/api/detection/*` 等。这些命名主要用于兼容既有前端调用与现有代码结构，不代表项目主任务仍是目标检测。当前核心业务已经统一为“土地利用语义分割分析”。

---

## 2. 当前已完成功能

### 2.1 前端

当前前端基于 **Vue 3 + Vite + Element Plus** 构建，已完成以下内容：

- 登录、注册、忘记密码页面
- 土地利用分析主页面
- 历史记录页面
- 分类体系页面
- AI 问答页面
- 个人中心页面
- 主布局、侧边导航、顶部栏等公共框架
- 分析结果图、类别统计、模型信息等展示区域
- API 请求封装与前后端联调基础

其中，`DetectionPage.vue` 已完成与后端单图分析接口的联调，可完成上传图像、触发推理、回显结果图与统计信息等主流程。

### 2.2 后端

当前后端基于 **FastAPI** 开发，已完成以下核心能力：

- 应用启动、CORS、中间件、异常处理注册
- 静态资源目录挂载：`/static`
- 数据库初始化与健康检查
- 用户认证接口
- 个人中心相关接口
- 历史记录相关接口
- 单图语义分割分析接口
- 目标类别列表、模型列表、分析详情等接口
- 平台化子路由聚合与分模块挂载

### 2.3 AI 推理与数据能力

当前 AI 相关能力包括：

- SegFormer 模型结构封装
- 本地离线模型权重加载
- 图像预处理、推理、后处理
- 掩膜图、结果图、类别统计生成
- UCMerced 语义分割元数据管理
- 数据处理与训练脚本目录组织
- 训练产物目录管理与实验记录文件预留

### 2.4 工程与部署能力

当前工程侧已具备：

- `.env.example` 环境变量示例
- `docker-compose.yml` 编排入口
- `docker/`、`storage/` 基础目录
- PostgreSQL / Redis / MinIO 持久化挂载目录预留
- 本地相对路径驱动的模型与数据配置方式
- 文档化的本地运行说明、目录说明、接口说明

---

## 3. 当前系统定位

当前项目并不是“只剩页面骨架的演示仓库”，而是处于以下阶段：

> **“SegFormer 单图语义分割主链路已完成，基础业务接口已接入，平台化能力已具备后端结构与文档基础，正在向可维护、可扩展的分析平台演进。”**

从当前代码结构看，项目已包含两条并行但关联的能力线：

### 3.1 现已可运行的核心主链路
- 前端上传图像
- 后端接收文件并保存
- SegFormer 执行推理
- 生成结果图 / 掩膜图 / 类别统计
- 前端展示分析结果

### 3.2 已接入的基础平台能力
- 认证接口
- 历史记录接口
- 个人资料接口
- 数据集管理接口
- 训练任务接口
- 模型注册接口
- 推理历史接口
- 平台健康检查接口

也就是说，当前仓库已经从“纯单图演示”扩展到了“分析主链路 + 平台能力底座”的复合形态。

---

## 4. 技术栈

### 前端
- Vue 3
- Vite
- Vue Router
- Element Plus
- Axios
- Pinia

### 后端
- FastAPI
- Uvicorn
- Pydantic / pydantic-settings
- SQLAlchemy
- PostgreSQL（已接入初始化与连接检查）
- PyTorch
- Transformers
- Pillow
- OpenCV
- NumPy

### AI / 数据
- SegFormer
- UCMerced 21 类场景语义分割数据
- 本地 metadata 配置体系
- 数据处理与训练脚本

### 基础设施与部署
- Docker / Docker Compose
- PostgreSQL
- Redis
- MinIO

---

## 5. 核心目录结构

```text
Land_use_classification_system/
├── backend/                         # FastAPI 后端、AI 推理、数据处理与训练脚本
├── frontend/                        # Vue 3 前端项目
├── docs/                            # 项目说明文档与开发指导文档
├── docker/                          # 容器化相关目录预留
├── scripts/                         # 项目级辅助脚本
├── storage/                         # 本地存储挂载目录（PostgreSQL / Redis / MinIO）
├── .env.example                     # 环境变量示例
├── docker-compose.yml               # 容器编排入口
└── README.md                        # 项目总说明
```

更详细的目录职责说明见：

- `docs/项目整体目录功能说明.md`

---

## 6. 后端接口概览

### 6.1 基础接口
- `GET /`
  - 返回服务名称、版本、运行状态
- `GET /health`
  - 返回应用健康状态与数据库连接状态

### 6.2 认证与用户相关接口
统一挂载在 `/api` 下，包含以下模块能力：

- 登录、注册、忘记密码、退出登录
- 获取当前用户信息
- 获取 / 更新个人资料
- 上传头像
- 修改密码
- 偏好设置、通知、API Key、存储占用、AI 配置等接口

### 6.3 分析与历史相关接口
统一挂载在 `/api` 下，当前已包含：

- 单图分析接口
- 目标类别列表接口
- 模型列表接口
- 分析历史查询接口
- 分析详情接口
- 历史记录列表、详情、删除、批量删除、下载等接口

### 6.4 平台化接口
统一前缀为：

- `/api/platform`

当前已挂载的子模块包括：

- 平台健康检查
- 数据集管理
- 训练任务管理
- 模型注册表
- 推理历史

详细说明见：

- `docs/平台接口调用说明.md`

---

## 7. 前端页面概览

当前前端已包含以下页面：

- `/login` 登录页
- `/register` 注册页
- `/forgot-password` 忘记密码页
- `/detection` 土地利用分析页
- `/history` 历史记录页
- `/qa` AI 问答页
- `/targets` 分类体系页
- `/profile` 个人中心页

其中当前最完整的业务主链路页面为：

- `frontend/src/views/DetectionPage.vue`

该页面已完成：

- 图像上传
- 模型选择
- 分析触发
- 原图 / 结果图对比
- 类别统计展示
- 模型信息与说明展示

---

## 8. 单图分析主流程

当前单图分析链路如下：

1. 前端在分析页面选择遥感图像
2. 前端调用单图分析接口并上传文件
3. 后端保存上传文件到静态目录
4. 后端加载 SegFormer 模型执行推理
5. 生成分割结果图、掩膜图与类别统计
6. 结果文件保存到 `backend/static/results/`
7. 后端返回结果 URL、统计结果、模型信息、耗时等字段
8. 前端渲染结果图与类别明细

---

## 9. 环境要求

### 后端
- Python 3.10+
- pip

### 前端
- Node.js 18+
- npm

### 可选环境
- NVIDIA GPU + CUDA
- Docker
- Docker Compose

---

## 10. 本地启动方式

### 10.1 启动后端

建议先在项目根目录创建虚拟环境并安装依赖：

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
python backend/main.py
```

后端启动成功后，可访问：

- 服务首页：`http://127.0.0.1:8000/`
- 健康检查：`http://127.0.0.1:8000/health`
- Swagger 文档：`http://127.0.0.1:8000/docs`

### 10.2 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认访问地址通常为：

- `http://127.0.0.1:5173`

### 10.3 运行前注意事项

当前项目在本地运行时，需重点确认以下资源已准备完整：

- SegFormer 模型权重文件
- `experiment_record.json`
- `backend/data/processed/ucmerced_seg/metadata/` 元数据目录
- `.env` 或 `.env.example` 中的模型与路径配置

更详细说明见：

- `docs/GitHub克隆后本地运行说明.md`

---

## 11. 环境变量说明

项目通过 `.env` / `.env.example` 管理环境变量。

当前需要重点关注的配置包括：

### 应用与端口
- `APP_ENV`
- `BACKEND_HOST`
- `BACKEND_PORT`
- `FRONTEND_PORT`
- `VITE_API_BASE_URL`

### 数据库与静态资源
- `DATABASE_URL`
- `STATIC_DIR`

### SegFormer 推理配置
- `SEGFORMER_MODEL_PATH`
- `SEGFORMER_METADATA_DIR`
- `SEGFORMER_EXPERIMENT_RECORD_PATH`
- `SEGFORMER_DEVICE`
- `SEGFORMER_IMAGE_SIZE`
- `SEGFORMER_OVERLAY_ALPHA`
- `SEGFORMER_USE_TRANSFORMERS`

### 扩展基础设施
- Redis 相关配置
- MinIO 相关配置
- 存储路径与平台配置项

---

## 12. 当前仓库中的主要文档

当前 `docs/` 目录中主要包括：

- `00_项目开发全流程总指南.md`
- `01_AI全栈工程师开发指导.md`
- `02_AI后端工程师开发指导.md`
- `03_AI前端工程师开发指导.md`
- `04_AI数据工程师开发指导.md`
- `05_AI部署工程师开发指导.md`
- `平台接口调用说明.md`
- `项目整体目录功能说明.md`
- `存储路径规范.md`
- `GitHub克隆后本地运行说明.md`
- `代码运行逻辑说明.md`

---

## 13. 当前仍需继续完善的方向

虽然当前项目已经具备较完整的工程骨架和主业务链路，但仍有以下方向值得继续推进：

1. 将历史 `detection` 命名逐步统一为更准确的 `analysis / segmentation`
2. 进一步统一接口字段与响应结构
3. 完善平台化接口的真实业务逻辑与数据落库
4. 打通训练任务异步执行闭环
5. 完善模型注册、模型激活、版本管理能力
6. 补齐 Dockerfile、Nginx 配置与完整部署说明
7. 加强历史记录、结果下载、批量分析等业务闭环

---

## 14. 总结

当前仓库已经完成了从单图语义分割演示到平台化工程骨架的关键过渡，具备以下明显特征：

- 单图土地利用语义分割主链路可运行
- 前后端联调基础完整
- 认证、个人中心、历史记录等业务接口已接入
- 平台健康、数据集、训练任务、模型注册、推理历史等平台接口已挂载
- 训练、推理、静态资源、数据目录组织较清晰
- 具备继续向“可维护、可扩展、可部署”的分析平台演进的基础

该项目当前最准确的定位是：

> **一个以 SegFormer 为核心、面向遥感土地利用语义分割场景、已具备平台化扩展能力的前后端分离分析平台。**
