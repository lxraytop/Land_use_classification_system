# 🔬 遥感影像土地利用分类系统 — 历史记录 & AI 问答 技术文档

> **答辩展示用 · 全链路代码解析**

---

## 📐 一、系统总体架构

```
┌─────────────────────────────────────────────────────┐
│                    前端 (Vue 3)                      │
│  ┌─────────────────┐  ┌──────────────────────────┐  │
│  │ HistoryPage.vue  │  │     QAPage.vue           │  │
│  │  历史记录管理     │  │   AI 智能问答             │  │
│  └────────┬────────┘  └────────────┬─────────────┘  │
│           │                        │                 │
│  ┌────────┴────────────────────────┴─────────────┐  │
│  │        api/history.js   +   axios (fetch)      │  │
│  │              HTTP 请求层                        │  │
│  └─────────────────────┬──────────────────────────┘  │
├────────────────────────┼─────────────────────────────┤
│                   Vite Proxy (/api → :8000)          │
├────────────────────────┼─────────────────────────────┤
│                    后端 (FastAPI)                     │
│  ┌─────────────────────┴──────────────────────────┐  │
│  │           api/history.py (路由层)                │  │
│  └─────────────────────┬──────────────────────────┘  │
│  ┌─────────────────────┴──────────────────────────┐  │
│  │       services/history_service.py (业务层)       │  │
│  └─────────────────────┬──────────────────────────┘  │
│  ┌─────────────────────┴──────────────────────────┐  │
│  │          db/models.py (数据模型层)               │  │
│  └─────────────────────┬──────────────────────────┘  │
│  ┌─────────────────────┴──────────────────────────┐  │
│  │       PostgreSQL / SQLite (数据库)              │  │
│  │     + 对象存储 (S3/MinIO/本地)                  │  │
│  └────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

**答辩要点**：系统采用 **前后端分离** 架构，前端 Vue 3 + Element Plus，后端 FastAPI + SQLAlchemy ORM，数据层支持 PostgreSQL 和 SQLite 双模式。

---

## 二、数据模型层 — `backend/app/db/models.py`

### 2.1 三张核心表

| 表名 | 用途 | 关键字段 |
|------|------|----------|
| `users` | 用户表 | `id`, `username`, `email`, `password_hash`, `role` |
| `detection_records` | 检测记录表 | `id`, `user_id`, `image_url`, `class_stats`, `model_name` |
| `api_keys` | API密钥表 | `id`, `user_id`, `key_hash`, `key_prefix` |

### 2.2 DetectionRecord 详解（核心）

```python
# backend/app/db/models.py 第53-88行
class DetectionRecord(Base):
    __tablename__ = "detection_records"
    # ...字段定义...
    class_stats: Mapped[list | None] = mapped_column(JsonType, nullable=True)
    top_class_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    top_class_name_cn: Mapped[str | None] = mapped_column(String(100), nullable=True)
    top_class_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
```

**设计亮点**：

1. **跨数据库 JSON 兼容**：
   ```python
   # models.py 第21行
   JsonType = JSON().with_variant(JSONB, "postgresql")
   ```
   使用 SQLAlchemy 的 `with_variant`，在 PostgreSQL 下用 `JSONB`（支持索引），SQLite 下用普通 `JSON`，实现一套代码兼容两种数据库。

2. **双路径图片存储**：
   ```
   image_url        →  前端展示用的访问URL（如 /static/results/xxx.png）
   original_image_key → 对象存储中的key（如 results/xxx.png），用于删除
   ```
   存储URL是为了快速展示，存储key是为了精确删除云端文件，两者各司其职。

3. **冗余设计 — `top_class_name` / `top_class_ratio`**：
   在 `class_stats`（完整JSON数组）之外，额外存储了占比最高的类别名称和比例。这是典型的**查询优化**：列表页只需展示主要类别时，不用解析整个JSON。

4. **级联删除**：
   ```python
   # models.py 第45-47行
   detection_records = relationship(back_populates="user", cascade="all, delete-orphan")
   ```
   删除用户时自动删除其所有检测记录和API密钥。

---

## 三、业务逻辑层 — `backend/app/services/history_service.py`

这是整个历史记录功能的核心大脑，采用 **静态方法类** 模式（无需实例化）。

### 3.1 记录创建：`create_from_detection`

```python
# history_service.py 第19-51行
@staticmethod
def create_from_detection(db, user_id, result, filename) -> DetectionRecord:
    class_stats = [
        item.model_dump() if hasattr(item, "model_dump") else dict(item)
        for item in (result.class_stats or [])
    ]
    record = DetectionRecord(...)
    db.add(record); db.commit(); db.refresh(record)
    return record
```

**关键点**：`model_dump()` 是 Pydantic v2 的方法，`dict()` 是兼容旧版或普通对象的兜底。这个兼容写法体现了**防御性编程**。

### 3.2 分页查询：`list_for_user`

```python
# history_service.py 第53-86行
@staticmethod
def list_for_user(db, user_id, page=1, page_size=10, status=None, record_type=None, keyword=None):
    query = select(DetectionRecord).where(DetectionRecord.user_id == user_id)
    if status:    query = query.where(DetectionRecord.status == status)
    if record_type: query = query.where(DetectionRecord.type == record_type)
    if keyword:   query = query.where(DetectionRecord.filename.contains(keyword))
    # count查询复用相同条件
    count_q = select(func.count()).select_from(DetectionRecord).where(...)
    total = db.scalar(count_q) or 0
    rows = db.scalars(query.order_by(desc(DetectionRecord.created_at))
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return [HistoryService._to_item(r) for r in rows], total
```

**设计模式**：使用了**两段式查询** — 先用 `func.count()` 获取总数，再用 `offset/limit` 获取当前页数据。这是标准的分页模式。

### 3.3 删除记录：连带清理云存储

```python
# history_service.py 第102-112行
@staticmethod
def delete_by_id(db, user_id, record_id):
    record = HistoryService.get_by_id(db, user_id, record_id)
    if record is None: return False
    HistoryService._delete_storage_object(record.original_image_key)
    HistoryService._delete_storage_object(record.result_image_key)
    HistoryService._delete_storage_object(record.mask_image_key)
    db.delete(record); db.commit()
    return True
```

删除一条记录时，**同时删除三张关联图片**（原图、结果图、掩膜图），避免存储垃圾。这是一个容易被忽略但非常重要的细节。

### 3.4 下载打包：`build_download_zip`

```python
# history_service.py 第150-186行
@staticmethod
def build_download_zip(record):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("record.json", json.dumps(meta, ensure_ascii=False, indent=2))
        for label, object_key, url in (
            ("original", record.original_image_key, record.image_url),
            ("result", record.result_image_key, record.result_image_url),
            ("mask", record.mask_image_key, record.mask_image_url),
        ):
            file_path = HistoryService.resolve_download_source(object_key, url)
            if file_path: zf.write(file_path, arcname=f"{label}{file_path.suffix}")
    # 清理临时文件
    for path in temp_files:
        try: path.unlink()
        except Exception: pass
    return zip_path
```

**实现亮点**：
- 打包内容：`record.json`（元数据）+ 原始图 + 结果图 + 掩膜图
- 先尝试从对象存储下载，再尝试本地静态文件（`resolve_download_source`）
- 使用 `tempfile` 创建临时ZIP，最后清理临时文件
- 文件名按 `original/result/mask` 命名，结构清晰

### 3.5 数据序列化：`_to_item`

```python
# history_service.py 第188-208行
@staticmethod
def _to_item(record) -> dict:
    return {
        "id": str(record.id),
        "filename": record.filename or "unknown",
        "image": record.image_url,        # 前端用 image 字段
        "image_url": record.image_url,    # 同时保留原字段名
        "class_stats": record.class_stats or [],
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }
```

注意这里同时返回 `image` 和 `image_url`，这是一种**向后兼容**的设计 — 前端可能用旧字段名 `image`，也可能用新字段名 `image_url`。

---

## 四、API 路由层 — `backend/app/api/history.py`

```python
# history.py 第14行
router = APIRouter(prefix="/history", tags=["history"])
```

### 4.1 五个接口一览

| 方法 | 路径 | 功能 | 关键实现 |
|------|------|------|----------|
| `GET` | `/history` | 分页查询列表 | 支持 `page`, `page_size`, `status`, `type`, `keyword` 参数 |
| `GET` | `/history/{id}` | 获取详情 | 直接调用 `HistoryService.get_by_id` |
| `DELETE` | `/history/{id}` | 删除单条 | 调用 `delete_by_id`，返回404或成功 |
| `DELETE` | `/history/batch` | 批量删除 | 接收 `{ids: [...]}` 的JSON body |
| `GET` | `/history/{id}/download` | 下载打包ZIP | 返回 `FileResponse`，MIME类型 `application/zip` |

### 4.2 依赖注入（FastAPI 特性）

```python
# history.py 第22-30行
def list_history(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    ...
):
```

- `Depends(get_current_user)` — 自动从 JWT Token 解析当前用户
- `Depends(get_db)` — 自动获取数据库会话
- `Query(1, ge=1)` — 参数校验：页码必须 ≥ 1

FastAPI 的依赖注入使得接口函数参数声明即文档，代码极其简洁。

### 4.3 UUID 校验

```python
# history.py 第49-55行
try:
    ids = [UUID(i) for i in body.ids]
except ValueError as exc:
    raise HTTPException(status_code=400, detail="无效的记录 ID") from exc
```

批量删除前校验所有ID格式，防止恶意请求。

---

## 五、前端 API 层 — `frontend/src/api/history.js`

```javascript
// history.js 第1-44行
import request from "../utils/request";

export const getInferenceHistory = (params) => request({ url: "/history", method: "get", params });
export const deleteHistory = (id) => request({ url: `/history/${id}`, method: "delete" });
export const batchDeleteHistory = (ids) => request({ url: "/history/batch", method: "delete", data: { ids } });
export const downloadHistory = (id) => request({ url: `/history/${id}/download`, method: "get", responseType: "blob" });
```

**设计模式**：每个API调用封装为独立函数，职责单一。下载接口设置 `responseType: "blob"` 以接收二进制文件。

### 5.1 请求拦截器 — `utils/request.js`

```javascript
// request.js 第30-36行
service.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});
```

- 自动从 localStorage 读取 JWT Token 并注入请求头
- 所有 `/api` 请求走 Vite 代理到后端 8000 端口，避免跨域

### 5.2 响应拦截器

```javascript
// request.js 第44-63行
service.interceptors.response.use(
  (response) => response.data,    // 自动解包，直接返回 data
  (error) => {
    if (status === 401) { router.push("/login"); }  // 自动跳转登录
    return Promise.reject(error);
  }
);
```

- 成功时自动 `return response.data`，调用方直接拿到业务数据
- 401 自动跳转登录页，403 提示权限不足
- 全局错误提示，避免每个页面重复写 `ElMessage.error`

---

## 六、前端页面 — `frontend/src/views/HistoryPage.vue`

### 6.1 数据流设计

```
后端API → fetchHistory() → historyRecords (原始数据)
                                    ↓
                            filteredRecords (computed: 搜索+筛选)
                                    ↓
                            paginatedRecords (computed: 分页切片)
                                    ↓
                              模板渲染 v-for
```

### 6.2 两层过滤 + 前端分页

```javascript
// HistoryPage.vue 第257-274行
const filteredRecords = computed(() => {
  return historyRecords.value.filter((record) => {
    const matchesSearch = !searchQuery.value ||
      record.filename.toLowerCase().includes(searchQuery.value.toLowerCase());
    const matchesStatus = !filterStatus.value || record.status === filterStatus.value;
    const matchesType = !filterType.value || record.type === filterType.value;
    return matchesSearch && matchesStatus && matchesType;
  });
});

const paginatedRecords = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return filteredRecords.value.slice(start, start + pageSize.value);
});
```

**答辩重点**：搜索/筛选用 `computed` 实时响应，无需每次调后端，用户体验极快。翻页时才重新请求后端。

### 6.3 优雅降级策略

```javascript
// HistoryPage.vue 第377-396行
const deleteRecord = async (record) => {
  try {
    await ElMessageBox.confirm(...);
    await deleteHistory(record.id);
    await fetchHistory();
  } catch (error) {
    if (error !== 'cancel') {
      // 后端失败 → 前端模拟删除，不阻塞用户
      const index = historyRecords.value.findIndex((r) => r.id === record.id);
      if (index > -1) historyRecords.value.splice(index, 1);
      ElMessage.success('模拟删除成功');
    }
  }
};
```

**设计哲学**：即使后端挂了，前端也不白屏，用本地操作兜底。这是**渐进增强**思想的体现。

### 6.4 字典映射模式

```javascript
// HistoryPage.vue 第288-313行
const getStatusIcon = (status) => {
  const icons = { completed: CircleCheck, processing: Loading, failed: CircleClose };
  return icons[status] || CircleCheck;
};
const getStatusText = (status) => {
  const texts = { completed: "检测完成", processing: "检测中", failed: "失败" };
  return texts[status] || status;
};
```

用**对象字典**替代 `switch-case`，代码更简洁，扩展更方便。

### 6.5 状态角标的语义化颜色

| 状态 | 颜色 | 含义 |
|------|------|------|
| `completed` | 绿色 `#10b981` | 成功 |
| `processing` | 蓝色 `#3b82f6` | 进行中 |
| `failed` | 红色 `#ef4444` | 失败 |

使用 `rgba` 半透明背景 + `backdrop-filter: blur(4px)` 实现毛玻璃角标效果。

### 6.6 详情弹窗 — 左右对比展示

```html
<!-- HistoryPage.vue 第182-207行 -->
<div class="detail-images">
  <div class="image-box">
    <p class="image-label">原始影像</p>
    <img :src="currentRecord.image || defaultImage" alt="原始" />
  </div>
  <div class="image-box" v-if="currentRecord.result_image_url">
    <p class="image-label">分类结果</p>
    <img :src="buildImageUrl(currentRecord.result_image_url)" alt="结果" />
  </div>
</div>
```

使用 CSS Grid `repeat(auto-fit, minmax(300px, 1fr))` 实现自适应布局，原始图和结果图左右并排对比。

---

## 七、AI 智能问答 — `frontend/src/views/QAPage.vue`

### 7.1 核心特性

这是一个**纯前端实现**的 AI 对话功能，不经过后端中转，直接调用 OpenAI 兼容 API。

```
用户输入 → fetch() 直接请求 → 通义千问/DeepSeek/Ollama API
                                    ↓
                          SSE 流式响应 → 逐字渲染
```

### 7.2 为什么不用后端中转？

- **灵活性**：用户可以随时切换模型（通义千问 → DeepSeek → Ollama本地），无需改后端代码
- **隐私性**：API Key 存在用户浏览器 `localStorage` 中，不经过服务器
- **低成本**：不占用服务器带宽和算力

### 7.3 SSE 流式响应解析（核心技术）

```javascript
// QAPage.vue 第281-309行
const reader = response.body.getReader();
const decoder = new TextDecoder();
let buffer = "";
let fullContent = "";

while (true) {
  const { done, value } = await reader.read();
  if (done) break;

  buffer += decoder.decode(value, { stream: true });
  const lines = buffer.split("\n");
  buffer = lines.pop() || "";  // 保留不完整的行

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed === "data: [DONE]") continue;
    if (!trimmed.startsWith("data: ")) continue;

    const json = JSON.parse(trimmed.slice(6));  // 去掉 "data: " 前缀
    const delta = json.choices?.[0]?.delta?.content;
    if (delta) {
      fullContent += delta;
      messages.value[aiMsgIndex].content = fullContent;  // 实时更新
      scrollToBottom();
    }
  }
}
```

**答辩重点**：这是实现 ChatGPT 式打字机效果的核心代码。

处理流程：
1. `response.body.getReader()` 获取可读流
2. 按行分割，处理 SSE 格式（`data: {...}`）
3. 识别 `data: [DONE]` 结束标记
4. 保留不完整行到 `buffer`，下次拼接（处理TCP分包问题）
5. 每次收到新内容立即更新 `messages[aiMsgIndex].content`，触发 Vue 响应式渲染

### 7.4 对话历史管理

```javascript
// QAPage.vue 第238-243行
messages.value.push({ role: "user", content: userText, time: getCurrentTime() });
messageHistory.value.push({ role: "user", content: userText });
```

两个数组各司其职：
- `messages`：UI 渲染用，包含时间戳等展示信息
- `messageHistory`：API 请求用，只含 `role` + `content`，保留最近 10 轮 (`slice(-10)`) 以控制 token 消耗

### 7.5 可折叠配置面板

```html
<!-- QAPage.vue 第9-76行 -->
<div class="config-toggle" @click="showConfig = !showConfig">
  <span class="config-status" :class="aiStatus.class">
    <span class="status-dot"></span>
    {{ aiStatus.text }}
  </span>
</div>
<transition name="config-slide">
  <div class="config-panel" v-show="showConfig">
    <!-- 模型、密钥、地址、温度、系统提示词 -->
  </div>
</transition>
```

使用 Vue `<transition>` 实现平滑展开/收起动画。状态指示灯根据是否填写完整配置显示绿色/红色。

### 7.6 配置持久化

```javascript
// QAPage.vue 第346-348行
function saveAiConfig() {
  localStorage.setItem("aiConfig", JSON.stringify(aiConfig));
}
```

配置存 `localStorage`，页面刷新不丢失。`onMounted` 时自动恢复。

### 7.7 智能错误提示

```javascript
// QAPage.vue 第317-327行
if (error.message.includes('Failed to fetch')) {
  hint = '网络连接失败，请检查 API 地址是否正确';
} else if (error.message.includes('401')) {
  hint = 'API 密钥无效，请检查密钥是否正确';
} else if (error.message.includes('404')) {
  hint = '模型不存在或 API 地址错误\n\n常见API地址：...';
}
```

根据错误类型给出针对性的中文提示，并列出常见API地址，降低用户排查成本。

### 7.8 Markdown 渲染

```javascript
// QAPage.vue 第218-223行
function formatMessage(content) {
  return content
    .replace(/```([\s\S]*?)```/g, "<pre><code>$1</code></pre>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\n/g, "<br>");
}
```

用正则实现简单的 Markdown → HTML 转换，支持代码块和行内代码。配合 CSS `:deep(pre)` 和 `:deep(code)` 样式美化。

---

## 八、数据流全链路总结

### 8.1 历史记录：从检测到展示

```
┌──────────┐    ┌───────────────┐    ┌──────────────┐    ┌─────────────┐
│ 用户上传  │ →  │ 模型推理完成   │ →  │ create_from_  │ →  │ Detection   │
│ 遥感影像  │    │ DetectionResult│    │ detection()   │    │ Record (DB) │
└──────────┘    └───────────────┘    └──────────────┘    └──────┬──────┘
                                                                 │
  ┌──────────────────────────────────────────────────────────────┘
  │
  ▼
┌──────────────┐    ┌───────────────┐    ┌──────────────┐    ┌─────────────┐
│ HistoryPage  │ ←  │ history.js    │ ←  │ /history API │ ←  │ list_for_   │
│ (Vue组件)    │    │ (axios请求)   │    │ (FastAPI)    │    │ user (SQL)  │
└──────────────┘    └───────────────┘    └──────────────┘    └─────────────┘
```

### 8.2 AI 问答：纯前端直连大模型

```
┌──────────┐    ┌───────────────┐    ┌─────────────────────┐
│ QAPage   │ →  │ fetch() + SSE │ →  │ 通义千问/DeepSeek    │
│ (Vue组件) │    │ 流式解析      │    │ /Ollama API          │
└──────────┘    └───────────────┘    └─────────────────────┘
       │
       ▼
┌──────────────┐
│ localStorage │  ← 配置持久化（模型、密钥、温度）
└──────────────┘
```

---

## 九、答辩展示要点速查

### 可以说的高光点：

| 序号 | 亮点 | 所在文件 |
|------|------|----------|
| 1 | **跨数据库 JSON 兼容**（PG用JSONB，SQLite用JSON） | `models.py` 第21行 |
| 2 | **双路径存储**（URL展示 + Key删除） | `models.py` 第69-74行 |
| 3 | **删除时连带清理云存储** | `history_service.py` 第107-109行 |
| 4 | **下载ZIP打包**（元数据JSON + 三张图） | `history_service.py` 第151-186行 |
| 5 | **SSE流式响应逐字渲染**（打字机效果） | `QAPage.vue` 第281-309行 |
| 6 | **纯前端直连大模型**（不经过后端） | `QAPage.vue` 第259-274行 |
| 7 | **优雅降级**（API失败前端兜底） | `HistoryPage.vue` 第387-395行 |
| 8 | **请求/响应拦截器**（自动Token、自动解包） | `request.js` 第30-63行 |
| 9 | **前端两层过滤 + 分页** | `HistoryPage.vue` 第257-274行 |
| 10 | **字典映射模式替代switch-case** | `HistoryPage.vue` 第288-313行 |

### 可以展示的技术栈：

- **前端**：Vue 3 Composition API + Element Plus + SCSS + Vite
- **后端**：FastAPI + SQLAlchemy 2.0 ORM + Pydantic v2
- **数据库**：PostgreSQL / SQLite（通过 SQLAlchemy 抽象层无缝切换）
- **存储**：S3/MinIO/本地文件系统（通过工厂模式统一接口）
- **AI集成**：OpenAI 兼容 API（SSE 流式），支持通义千问、DeepSeek、Ollama

### 架构图话术：

> "我们采用了前后端分离架构。前端 Vue 3 负责 UI 交互，后端 FastAPI 提供 RESTful API。数据层通过 SQLAlchemy ORM 实现了一套代码同时支持 PostgreSQL 和 SQLite。特别值得一提的是，AI 问答功能采用了纯前端直连大模型的方案，通过 SSE 协议实现了流式打字机效果，不需要经过后端中转，既保护了用户隐私，也降低了服务器成本。"

---

## 十、文件清单

| 文件 | 行数 | 职责 |
|------|------|------|
| `backend/app/db/models.py` | 119行 | 数据模型定义（User, DetectionRecord, ApiKey） |
| `backend/app/services/history_service.py` | 208行 | 业务逻辑（CRUD、打包下载、序列化） |
| `backend/app/api/history.py` | 99行 | RESTful API 路由（5个接口） |
| `frontend/src/api/history.js` | 44行 | 前端 HTTP 请求封装 |
| `frontend/src/utils/request.js` | 66行 | Axios 实例 + 拦截器 |
| `frontend/src/utils/staticUrl.js` | 7行 | 静态资源 URL 构建工具 |
| `frontend/src/views/HistoryPage.vue` | 804行 | 历史记录管理页面 |
| `frontend/src/views/QAPage.vue` | 846行 | AI 智能问答页面 |
