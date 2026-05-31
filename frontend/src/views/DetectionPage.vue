<template>
  <div class="detection-workspace">
    <!-- 顶部控制栏 -->
    <div class="control-bar">
      <div class="control-left">
        <div class="model-picker">
          <span class="model-label">模型</span>
          <el-select v-model="selectedModel" class="model-select" :loading="modelsLoading">
            <el-option
              v-for="m in modelOptions"
              :key="m.id"
              :label="m.available ? m.name : `${m.name}（不可用）`"
              :value="m.id"
              :disabled="!m.available"
            />
          </el-select>
        </div>
        <div class="mode-tabs">
          <button
            v-for="mode in compareModes"
            :key="mode.key"
            class="mode-tab"
            :class="{ active: compareMode === mode.key }"
            @click="compareMode = mode.key"
          >
            <el-icon :size="14"><component :is="mode.icon" /></el-icon>
            {{ mode.name }}
          </button>
        </div>
      </div>
      <div class="control-right">
        <el-button class="btn-outline" @click="handleRedetect">
          <el-icon><Refresh /></el-icon>
          重新分析
        </el-button>
        <el-button class="btn-neon" @click="handleViewReport">查看分类报告</el-button>
      </div>
    </div>

    <!-- 上传区域 -->
    <div class="upload-zone">
      <div
        v-for="tab in functionTabs"
        :key="tab.key"
        class="upload-trigger"
        :class="{ active: activeTab === tab.key }"
        :data-key="tab.key"
        @click="handleTabClick(tab.key)"
      >
        <input
          type="file"
          :accept="tab.accept"
          :multiple="tab.multiple"
          class="file-input"
          @change="handleFileChange($event, tab.key)"
          @click.stop
          ref="fileInputs"
        />
        <div class="trigger-icon">
          <el-icon :size="22"><component :is="tab.icon" /></el-icon>
        </div>
        <span class="trigger-name">{{ tab.name }}</span>
      </div>
    </div>

    <!-- 主画布区 -->
    <div class="canvas-layout">
      <!-- 图像查看器 -->
      <div class="image-viewer">
        <div class="viewer-header">
          <span class="viewer-title">
            <el-icon><Picture /></el-icon>
            影像对比
          </span>
          <span class="viewer-badge" v-if="detectionResult">
            <el-icon><Check /></el-icon>
            分析完成 · {{ detectionResult.class_stats?.length || 0 }} 个类别
          </span>
        </div>

        <div class="viewer-content">
          <template v-if="!detectionResult">
            <div class="viewer-empty">
              <el-icon :size="48" class="empty-icon"><Monitor /></el-icon>
              <p class="empty-title">上传影像开始分析</p>
              <p class="empty-desc">点击上方的单图分析按钮上传遥感影像</p>
            </div>
          </template>
          <template v-else>
            <div class="compare-grid" :class="compareMode">
              <div class="compare-frame">
                <img :src="originalImage" alt="原始图片" class="compare-img" />
                <div class="frame-label">
                  <span class="label-dot original" />
                  原始影像
                </div>
              </div>
              <div class="compare-frame">
                <img :src="resultImage" alt="分类结果" class="compare-img" />
                <div class="frame-label">
                  <span class="label-dot result" />
                  分类结果
                </div>
                <div class="frame-badge">
                  <el-icon :size="12"><Check /></el-icon>
                  {{ detectionResult.detection_time }}s
                </div>
              </div>
            </div>
          </template>
        </div>
      </div>

      <!-- 侧边结果面板 -->
      <aside class="results-panel">
        <!-- 结果明细 -->
        <div class="panel-section">
          <h4 class="section-heading">
            <el-icon :size="14"><List /></el-icon>
            结果明细
          </h4>

          <div v-if="!detectionResult || !detectionResult.class_stats?.length" class="section-empty">
            <el-icon :size="32"><CircleCheck /></el-icon>
            <p>暂未生成分类结果</p>
          </div>
          <div v-else class="result-items">
            <div
              v-for="(item, index) in detectionResult.class_stats"
              :key="`${item.class_id}-${item.class_name}`"
              class="result-item"
            >
              <div class="item-left">
                <span
                  class="item-color"
                  :style="{ backgroundColor: item.color }"
                ></span>
                <div class="item-texts">
                  <span class="item-name">{{ item.class_name_cn }}</span>
                  <span class="item-subname">{{ item.class_name }}</span>
                </div>
              </div>
              <span class="item-conf">
                {{ formatRatio(item.ratio) }}
              </span>
            </div>
          </div>
        </div>

        <!-- 模型信息 -->
        <div class="panel-section">
          <h4 class="section-heading">
            <el-icon :size="14"><Grid /></el-icon>
            模型信息
          </h4>
          <div class="model-info-grid">
            <div class="info-row">
              <span class="info-key">模型名称</span>
              <span class="info-val mono">{{ selectedModel }}</span>
            </div>
            <div class="info-row">
              <span class="info-key">版本</span>
              <span class="info-val mono">v1.0.0</span>
            </div>
            <div class="info-row">
              <span class="info-key">耗时</span>
              <span class="info-val mono">
                {{ detectionResult ? detectionResult.detection_time + 's' : '—' }}
              </span>
            </div>
          </div>
        </div>

        <!-- 结果说明 -->
        <div class="panel-section">
          <h4 class="section-heading">
            <el-icon :size="14"><ChatDotRound /></el-icon>
            说明
          </h4>
          <p class="section-note">
            <template v-if="!detectionResult">
              当前尚未上传待分析影像。上传后系统将自动执行分类推理。
            </template>
            <template v-else>
              结果由临时演示模型生成，用于前后端联调与页面展示。本次返回
              <strong>{{ detectionResult.class_stats?.length || 0 }}</strong> 条地类统计，模型标识为
              <code>{{ detectionResult.model_name }}</code>。
            </template>
          </p>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
// 土地利用分析主页面：负责模型选择、图片上传、调用后端分析接口、
// 展示原图与分类结果，并将最近一次分析结果缓存到 sessionStorage 供报告页复用。
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElLoading } from 'element-plus'
import {
  Picture,
  Plus,
  Folder,
  Monitor,
  Check,
  Grid,
  List,
  CircleCheck,
  ChatDotRound,
  Refresh,
  Minus,
} from '@element-plus/icons-vue'
import { detectSingleImage, getModelList } from '../api/detection'
import { buildStaticUrl } from '../utils/staticUrl'
import { getErrorMessage } from '../utils/request'

const router = useRouter()

// 页面核心状态：包括当前模型、模型列表、当前分析模式与最近一次分析结果。
const selectedModel = ref('segformer-ucmerced-v1')
const modelOptions = ref([])
const modelsLoading = ref(false)
const activeTab = ref('single')
const compareMode = ref('side')
const originalImage = ref('')
const resultImage = ref('')
const detectionResult = ref(null)
const isDetecting = ref(false)

const compareModes = [
  { key: 'side', name: '并排对比', icon: Minus },
  { key: 'grid', name: '栅格对比', icon: Grid },
]

const buildBackendFileUrl = buildStaticUrl

const loadModels = async () => {
  // 页面初始化时向后端请求可用模型列表，并同步默认模型。
  modelsLoading.value = true
  try {
    const res = await getModelList()
    if (res.data?.length) {
      modelOptions.value = res.data
      if (res.default_model) {
        selectedModel.value = res.default_model
      }
    }
  } catch (e) {
    console.warn('加载模型列表失败', e)
    modelOptions.value = [
      {
        id: 'segformer-ucmerced-v1',
        name: 'SegFormer UCMerced',
        available: false,
        description: '请启动后端',
      },
    ]
  } finally {
    modelsLoading.value = false
  }
}

onMounted(loadModels)

const functionTabs = [
  {
    key: 'single',
    name: '单图分析',
    icon: Picture,
    accept: 'image/*',
    multiple: false,
  },
]

const formatRatio = (ratio) => {
  // 将后端返回的小数占比转换为百分比文本，供结果侧栏展示。
  const numeric = Number(ratio ?? 0)
  return `${(numeric * 100).toFixed(2)}%`
}

const fileInputs = ref([])

const handleTabClick = (key) => {
  // 点击功能卡片时切换当前模式，并主动触发隐藏文件选择框。
  activeTab.value = key
  const triggers = document.querySelectorAll('.upload-trigger')
  let target = null
  triggers.forEach((t) => {
    if (t.getAttribute('data-key') === key) target = t
  })
  if (target) {
    target.querySelector('.file-input')?.click()
  }
}

const handleFileChange = async (event, tabKey) => {
  // 统一处理文件选择结果，目前仅支持单图分析入口。
  event.stopPropagation()
  event.preventDefault()
  const files = event.target.files
  if (files && files.length > 0) {
    if (tabKey === 'single') {
      await performSingleDetection(files[0])
    }
  }
  // 清空 input 值，保证再次选择同一文件时也能触发 change 事件。
  setTimeout(() => {
    event.target.value = ''
  }, 0)
}

const performSingleDetection = async (file) => {
  // 单图分析主流程：构造表单、请求后端、更新页面状态并缓存报告数据。
  const loading = ElLoading.service({
    lock: true,
    text: '正在分析中...',
    background: 'rgba(0, 0, 0, 0.7)',
  })

  try {
    isDetecting.value = true
    const formData = new FormData()
    formData.append('file', file)
    formData.append('model_name', selectedModel.value)
    originalImage.value = URL.createObjectURL(file)

    const response = await detectSingleImage(formData)
    if (response.success && response.data) {
      detectionResult.value = response.data
      resultImage.value = buildBackendFileUrl(response.data.result_image_url)
      sessionStorage.setItem('latestClassificationReport', JSON.stringify(response.data))
      ElMessage.success('分析成功！')
    } else {
      ElMessage.error(response.message || '分析失败')
    }
  } catch (error) {
    console.error('分析错误:', error)
    ElMessage.error('分析失败：' + getErrorMessage(error))
  } finally {
    isDetecting.value = false
    loading.close()
  }
}

const handleRedetect = () => {
  // 复用上传入口，允许用户快速重新选择文件并再次发起分析。
  const triggers = document.querySelectorAll('.upload-trigger')
  let target = null
  triggers.forEach((t) => {
    if (t.getAttribute('data-key') === 'single') target = t
  })
  if (target) {
    target.querySelector('.file-input')?.click()
  }
}

const handleViewReport = () => {
  // 只有在存在分析结果时才允许跳转报告页，避免空页面展示。
  if (!detectionResult.value) {
    ElMessage.warning('请先完成一次分析后再查看分类报告')
    return
  }
  router.push('/classification-report')
}
</script>

<style scoped lang="scss">
.detection-workspace {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
  max-width: 1400px;
  margin: 0 auto;
}

/* 控制栏 */
.control-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-5);
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg);
  flex-wrap: wrap;
  gap: var(--space-3);
}

.control-left {
  display: flex;
  align-items: center;
  gap: var(--space-5);
}

.model-picker {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.model-label {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  font-weight: var(--font-medium);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.model-select {
  width: 180px;
}

.mode-tabs {
  display: flex;
  gap: var(--space-1);
  background: var(--bg-surface);
  border-radius: var(--radius-md);
  padding: 3px;
}

.mode-tab {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-sm);
  border: none;
  background: transparent;
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
  cursor: pointer;
  transition: all var(--transition-base);

  &:hover {
    color: var(--text-primary);
  }

  &.active {
    background: var(--accent-soft);
    color: var(--accent-mid);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  }
}

.control-right {
  display: flex;
  gap: var(--space-2);
}

.btn-outline {
  border-radius: var(--radius-md);
  border: 1px solid var(--border-default);
  background: var(--bg-surface);
  color: var(--text-primary);

  &:hover {
    border-color: var(--accent-border);
    color: var(--accent-mid);
  }
}

.btn-neon {
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--accent-start), var(--accent-end));
  border: none;
  color: #fff;
  font-weight: var(--font-semibold);

  &:hover {
    box-shadow: 0 4px 16px var(--accent-glow);
  }
}

/* 上传区域 */
.upload-zone {
  display: flex;
  gap: var(--space-3);
  justify-content: flex-start;
}

.upload-trigger {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-5) var(--space-4);
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
  overflow: hidden;
  min-width: 160px;

  &::before {
    content: '';
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%) scaleX(0);
    width: 50%;
    height: 2px;
    background: linear-gradient(90deg, var(--accent-start), var(--accent-end));
    transition: transform var(--transition-base);
  }

  &:hover {
    background: var(--bg-surface-hover);
    border-color: var(--accent-border);
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);

    &::before { transform: translateX(-50%) scaleX(1); }

    .trigger-icon {
      transform: scale(1.1);
      box-shadow: 0 4px 16px var(--accent-glow);
    }
  }

  &.active {
    background: var(--accent-soft);
    border-color: var(--accent-border);
    box-shadow: 0 0 24px rgba(139, 92, 246, 0.1);

    &::before { transform: translateX(-50%) scaleX(1); }

    .trigger-icon {
      box-shadow: 0 4px 20px var(--accent-glow);
    }
  }
}

.file-input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
  z-index: 10;
}

.trigger-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, var(--accent-start), var(--accent-end));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  transition: all var(--transition-base);
  box-shadow: 0 2px 8px var(--accent-glow);
}

.trigger-name {
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--text-primary);
}

/* 主画布区 */
.canvas-layout {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: var(--space-5);
  align-items: start;
}

/* 图像查看器 */
.image-viewer {
  background: var(--glass-bg);
  backdrop-filter: blur(var(--glass-blur));
  -webkit-backdrop-filter: blur(var(--glass-blur));
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.viewer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--border-subtle);
}

.viewer-title {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--text-primary);
}

.viewer-badge {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  background: var(--color-success-soft);
  color: var(--color-success);
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
}

.viewer-content {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-5);
}

.viewer-empty {
  text-align: center;
  padding: var(--space-10) var(--space-5);
}

.empty-icon {
  color: var(--text-tertiary);
  margin-bottom: var(--space-4);
  opacity: 0.4;
}

.empty-title {
  font-size: var(--text-lg);
  font-weight: var(--font-semibold);
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.empty-desc {
  font-size: var(--text-sm);
  color: var(--text-tertiary);
  max-width: 400px;
  margin: 0 auto;
  line-height: var(--leading-relaxed);
}

/* 对比网格 */
.compare-grid {
  display: grid;
  width: 100%;
  gap: var(--space-3);

  &.side {
    grid-template-columns: 1fr 1fr;
  }

  &.grid {
    grid-template-columns: 1fr;
  }
}

.compare-frame {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  aspect-ratio: 4 / 3;

  &:hover {
    border-color: var(--accent-border);
  }
}

.compare-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.frame-label {
  position: absolute;
  bottom: 0;
  inset-inline: 0;
  padding: var(--space-2) var(--space-3);
  background: linear-gradient(to top, rgba(0,0,0,0.7), transparent);
  color: #fff;
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  backdrop-filter: blur(4px);
}

.label-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;

  &.original {
    background: var(--cyan-end);
    box-shadow: 0 0 6px var(--cyan-glow);
  }

  &.result {
    background: var(--accent-mid);
    box-shadow: 0 0 6px var(--accent-glow);
  }
}

.frame-badge {
  position: absolute;
  top: var(--space-3);
  right: var(--space-3);
  display: flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-full);
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border);
  color: var(--text-primary);
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
  font-family: var(--font-mono);
}

/* 侧边结果面板 */
.results-panel {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.panel-section {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg);
  padding: var(--space-4);
  box-shadow: var(--shadow-card);
}

.section-heading {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--border-subtle);
}

.section-empty {
  text-align: center;
  padding: var(--space-6) 0;
  color: var(--text-tertiary);
  font-size: var(--text-sm);

  .el-icon {
    margin-bottom: var(--space-2);
    opacity: 0.4;
  }
}

.result-items {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  max-height: 240px;
  overflow-y: auto;
}

.result-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  background: var(--bg-surface);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
}

.item-left {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
}

.item-color {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
  border: 1px solid rgba(0, 0, 0, 0.08);
}

.item-texts {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.item-name {
  font-size: var(--text-sm);
  color: var(--text-primary);
  font-weight: var(--font-medium);
}

.item-subname {
  font-size: var(--text-xs);
  color: var(--text-secondary);
}

.item-bar {
  height: 4px;
  background: var(--bg-surface-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.item-bar-fill {
  height: 100%;
  border-radius: var(--radius-full);
  background: linear-gradient(90deg, var(--accent-start), var(--accent-mid));
  box-shadow: 0 0 6px var(--accent-glow);
  transition: width var(--transition-slow);
}

.item-conf {
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  color: var(--accent-mid);
  font-family: var(--font-mono);
  flex-shrink: 0;
  min-width: 52px;
  text-align: right;
}

.model-info-grid {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--border-subtle);

  &:last-child { border-bottom: none; }
}

.info-key {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

.info-val {
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
  color: var(--text-primary);

  &.mono {
    font-family: var(--font-mono);
  }
}

.section-note {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: var(--leading-relaxed);

  strong {
    color: var(--accent-mid);
    font-weight: var(--font-semibold);
  }

  code {
    font-family: var(--font-mono);
    padding: 1px 6px;
    border-radius: var(--radius-sm);
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    font-size: var(--text-xs);
  }
}

@media (max-width: 1024px) {
  .canvas-layout {
    grid-template-columns: 1fr;
  }

  .results-panel {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
}

@media (max-width: 640px) {
  .upload-zone {
    flex-wrap: wrap;
  }

  .control-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .control-left {
    flex-wrap: wrap;
  }

  .control-right {
    justify-content: stretch;

    .el-button { flex: 1; }
  }
}
</style>
