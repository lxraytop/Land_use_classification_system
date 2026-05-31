# Vue 3 + Vite

This template should help get you started developing with Vue 3 in Vite. The template uses Vue 3 `<script setup>` SFCs, check out the [script setup docs](https://v3.vuejs.org/api/sfc-script-setup.html#sfc-script-setup) to learn more.

Learn more about IDE Support for Vue in the [Vue Docs Scaling up Guide](https://vuejs.org/guide/scaling-up/tooling.html#ide-support).

<!-- DOC_PROGRESS_SYNC_START -->
## 当前前端进度同步（2026-05-25）

### 当前页面现状
当前前端工程中已经存在以下页面或视图结构：

- `DetectionPage.vue`
- `HistoryPage.vue`
- `LoginPage.vue`
- `RegisterPage.vue`
- `ProfilePage.vue`
- `QAPage.vue`
- `TargetsPage.vue`

### 当前状态判断
- 已具备核心页面骨架与基础路由结构
- 单图检测相关页面为当前主线页面
- 登录、注册、个人中心、历史记录等页面已具备入口，但多数仍需继续接入真实平台接口

### 当前前端主线
现阶段前端主线应保持为：

1. 稳定单图分析页展示
2. 统一结果展示字段
3. 为历史记录、登录态、平台接口预留前端接入点

### 后续重点
- 在 `request.js` 中补充 token 注入与统一错误处理
- 将 `DetectionPage` 与 `HistoryPage` 建立真实接口联动
- 为 `/api/platform/*` 新接口预留封装
- 在 store 中补充用户态、模型态、筛选态

<!-- DOC_PROGRESS_SYNC_END -->
