<template>
  <div class="topbar-wrapper">
    <div class="topbar">
      <!-- 左侧：面包屑 -->
      <div class="topbar-left">
        <div class="breadcrumb">
          <el-icon class="breadcrumb-icon"><House /></el-icon>
          <span class="breadcrumb-separator">/</span>
          <span class="breadcrumb-text">{{ currentPageName }}</span>
        </div>
      </div>

      <!-- 中央：主题切换 -->
      <div class="topbar-center">
        <div class="theme-toggle" @click="themeStore.toggle">
          <!-- 太阳 -->
          <transition name="icon-fade" mode="out-in">
            <el-icon :size="16" class="toggle-icon sun" v-if="themeStore.isDark">
              <Sunny />
            </el-icon>
            <el-icon :size="16" class="toggle-icon moon" v-else>
              <Moon />
            </el-icon>
          </transition>
          <div class="toggle-track">
            <div class="toggle-thumb" :class="{ active: themeStore.isDark }">
              <div class="thumb-inner" />
            </div>
          </div>
          <span class="toggle-label">{{ themeStore.isDark ? '深色' : '浅色' }}</span>
        </div>
      </div>

      <!-- 右侧：状态 + 用户 -->
      <div class="topbar-right">
        <div class="status-dot">
          <span class="dot" />
          <span class="status-text">就绪</span>
        </div>

        <div class="user-pill">
          <el-avatar size="26" class="user-avatar">
            <img
              src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png"
              alt="用户"
            />
          </el-avatar>
          <span class="user-name">{{ displayUserName }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useThemeStore } from '../stores/theme'
import { getCurrentUser } from '../api/auth'
import { House, Sunny, Moon } from '@element-plus/icons-vue'

const route = useRoute()
const themeStore = useThemeStore()
const currentUser = ref(null)

const pageNames = {
  '/home': '导航首页',
  '/detection': '土地利用判别',
  '/history': '历史记录',
  '/qa': 'AI 问答',
  '/targets': '分类体系',
  '/profile': '个人中心',
}

const currentPageName = computed(() => pageNames[route.path] || '未知页面')
const displayUserName = computed(() => currentUser.value?.username || '未登录')

const loadCurrentUser = async () => {
  const token = localStorage.getItem('token')
  if (!token) {
    currentUser.value = null
    return
  }

  try {
    const response = await getCurrentUser()
    currentUser.value = response.user || null
  } catch (error) {
    console.warn('获取当前登录用户失败', error)
    currentUser.value = null
  }
}

onMounted(loadCurrentUser)
</script>

<style scoped lang="scss">
.topbar-wrapper {
  grid-column: 2;
  grid-row: 1;
  position: relative;
  z-index: 25;
  display: flex;
  justify-content: center;
  padding: var(--space-3) var(--space-6) 0;
}

.topbar {
  width: 100%;
  max-width: 100%;
  height: var(--topbar-height);
  background: var(--topbar-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--topbar-border);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--space-4);
  box-shadow: var(--shadow-card);
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-border), transparent);
    opacity: 0.6;
  }
}

/* 左侧面包屑 */
.topbar-left {
  flex: 1;
  min-width: 0;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
}

.breadcrumb-icon {
  color: var(--text-tertiary);
}

.breadcrumb-separator {
  color: var(--border-default);
  opacity: 0.5;
}

.breadcrumb-text {
  color: var(--text-primary);
  font-weight: var(--font-semibold);
}

/* 中央主题切换 */
.topbar-center {
  display: flex;
  justify-content: center;
}

.theme-toggle {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-1);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all var(--transition-base);
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  user-select: none;

  &:hover {
    background: var(--bg-surface-hover);
    border-color: var(--accent-border);
    box-shadow: 0 0 16px var(--accent-glow);
  }
}

.toggle-icon {
  color: var(--text-tertiary);
  padding: var(--space-1);
  transition: all var(--transition-base);

  &.sun {
    color: var(--color-warning);
  }

  &.moon {
    color: var(--accent-mid);
  }
}

.toggle-track {
  width: 36px;
  height: 20px;
  border-radius: var(--radius-full);
  background: var(--bg-surface);
  border: 1px solid var(--border-default);
  position: relative;
  overflow: hidden;
  transition: all var(--transition-base);

  .theme-toggle:hover & {
    border-color: var(--accent-border);
  }
}

.toggle-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--accent-mid);
  transition: all var(--transition-base);
  box-shadow: 0 0 8px var(--accent-glow);

  &.active {
    left: calc(100% - 16px);
    background: var(--accent-start);
  }
}

.thumb-inner {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
}

.toggle-label {
  font-size: var(--text-xs);
  color: var(--text-secondary);
  font-weight: var(--font-medium);
  min-width: 28px;
}

/* 右侧 */
.topbar-right {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-3);
  min-width: 0;
}

.status-dot {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  background: var(--color-success-soft);
  border: 1px solid rgba(16, 185, 129, 0.2);
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-success);
  box-shadow: 0 0 6px rgba(16, 185, 129, 0.5);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.status-text {
  font-size: var(--text-xs);
  color: var(--color-success);
  font-weight: var(--font-medium);
}

.user-pill {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-3) var(--space-1) var(--space-1);
  border-radius: var(--radius-full);
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  cursor: pointer;
  transition: all var(--transition-base);

  &:hover {
    background: var(--bg-surface-hover);
    border-color: var(--accent-border);
  }
}

.user-avatar {
  border: 2px solid var(--accent-border);
}

.user-name {
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  color: var(--text-primary);
}

/* 图标切换动画 */
.icon-fade-enter-active,
.icon-fade-leave-active {
  transition: all var(--transition-base);
}
.icon-fade-enter-from {
  opacity: 0;
  transform: scale(0.5) rotate(-90deg);
}
.icon-fade-leave-to {
  opacity: 0;
  transform: scale(0.5) rotate(90deg);
}

@media (max-width: 768px) {
  .topbar-wrapper {
    padding: var(--space-2) var(--space-4) 0;
  }

  .toggle-label {
    display: none;
  }

  .user-name {
    display: none;
  }

  .status-text {
    display: none;
  }
}
</style>
