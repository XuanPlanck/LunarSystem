<template>
  <aside
    class="sidebar"
    :class="{ 'sidebar--collapsed': collapsed, 'sidebar--resizing': isResizing }"
    :style="sidebarStyle"
  >
    <div class="sidebar-brand">
      <div class="brand-icon">
        <svg width="30" height="30" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="14" stroke="#13c2c2" stroke-width="2"/>
          <path d="M10 16 Q16 8 22 16 Q16 24 10 16Z" fill="#1890ff" opacity="0.85"/>
        </svg>
      </div>
      <transition name="fade-text">
        <div v-if="!collapsed" class="brand-text">
          <div class="brand-logo">LUNAR</div>
          <div class="brand-copy">遗忘复现平台</div>
        </div>
      </transition>
      <el-button
        class="collapse-btn"
        :icon="collapsed ? Expand : Fold"
        circle link size="small"
        @click="toggleCollapsed"
      />
    </div>

    <nav class="sidebar-nav">
      <el-tooltip
        v-for="item in menu" :key="item.path"
        :content="item.title" placement="right"
        :disabled="!collapsed"
      >
        <RouterLink :to="item.path" class="nav-item" exact-active-class="active-link">
          <el-icon :size="24" class="nav-icon"><component :is="item.icon" /></el-icon>
          <transition name="fade-text">
            <span v-if="!collapsed" class="nav-label">{{ item.title }}</span>
          </transition>
          <el-badge
            v-if="!collapsed && item.badge && item.badge() > 0"
            :value="item.badge()" :max="99" class="nav-badge"
          />
        </RouterLink>
      </el-tooltip>
    </nav>

    <div
      class="sidebar-resizer"
      role="separator"
      aria-orientation="vertical"
      :title="collapsed ? '向右拖拽展开菜单' : '拖拽调整菜单宽度'"
      @mousedown="startResize"
    ></div>
  </aside>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import {
  ChatLineRound, HomeFilled, Document, TrendCharts, 
  DataAnalysis, List, Expand, Fold, Cpu,
} from '@element-plus/icons-vue'

const SIDEBAR_STORAGE_KEY = 'lunar.sidebar.width'
const DEFAULT_WIDTH = 256
const COLLAPSED_WIDTH = 64
const MIN_WIDTH = 180
const MAX_WIDTH = 480
const COLLAPSE_THRESHOLD = 150

const collapsed = ref(false)
const sidebarWidth = ref(DEFAULT_WIDTH)
const lastExpandedWidth = ref(DEFAULT_WIDTH)
const isResizing = ref(false)

const sidebarStyle = computed(() => {
  const width = collapsed.value ? COLLAPSED_WIDTH : sidebarWidth.value
  return {
    width: `${width}px`,
    minWidth: `${width}px`,
  }
})

const clampWidth = (width) => Math.min(MAX_WIDTH, Math.max(MIN_WIDTH, width))

const setExpandedWidth = (width) => {
  const nextWidth = clampWidth(width)
  sidebarWidth.value = nextWidth
  lastExpandedWidth.value = nextWidth
  window.localStorage.setItem(SIDEBAR_STORAGE_KEY, String(nextWidth))
}

const toggleCollapsed = () => {
  collapsed.value = !collapsed.value
  if (!collapsed.value) setExpandedWidth(lastExpandedWidth.value)
}

const stopResize = () => {
  isResizing.value = false
  document.body.style.cursor = ''
  document.body.style.userSelect = ''
}

const onResize = (event) => {
  if (!isResizing.value) return

  if (event.clientX <= COLLAPSE_THRESHOLD) {
    collapsed.value = true
    return
  }

  collapsed.value = false
  setExpandedWidth(event.clientX)
}

const startResize = (event) => {
  event.preventDefault()
  isResizing.value = true
  document.body.style.cursor = 'col-resize'
  document.body.style.userSelect = 'none'
}

onMounted(() => {
  const savedWidth = Number.parseInt(window.localStorage.getItem(SIDEBAR_STORAGE_KEY) || '', 10)
  if (Number.isFinite(savedWidth)) setExpandedWidth(savedWidth)
  window.addEventListener('mousemove', onResize)
  window.addEventListener('mouseup', stopResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('mousemove', onResize)
  window.removeEventListener('mouseup', stopResize)
  stopResize()
})

const menu = [
  { path: '/',            title: '首页',      icon: HomeFilled  },
  { path: '/tech',        title: '技术方法',   icon: Document    },
  { path: '/training',    title: '遗忘工作台', icon: TrendCharts },
  { path: '/datasets',    title: '数据集',     icon: List        },
  { path: '/models',      title: '模型管理',   icon: Cpu         },
  { path: '/experiments', title: '实验列表',   icon: DataAnalysis},
  { path: '/evaluation',  title: '评估结果',   icon: TrendCharts},
  { path: '/inference',   title: '模型对话',   icon: ChatLineRound },
]
</script>

<style scoped>
.sidebar {
  --sidebar-item-padding-x: 10px;
  --sidebar-icon-slot: 30px;
  --sidebar-item-gap: 10px;
  padding: 20px 12px;
  background: rgba(14, 14, 38, 0.98);
  border-right: 1px solid rgba(255,255,255,0.06);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  align-self: flex-start;
  height: 100vh;
  max-height: 100vh;
  flex-shrink: 0;
  transition: width 0.25s ease, min-width 0.25s ease, padding 0.25s ease;
  overflow-x: hidden;
  overflow-y: auto;
}

.sidebar--collapsed { 
  padding: 20px 12px; 
}

.sidebar--resizing { 
  transition: none; 
}

.sidebar-brand {
  display: flex; 
  align-items: center; 
  gap: var(--sidebar-item-gap);
  padding: 0 var(--sidebar-item-padding-x);
  margin-bottom: 24px; 
  position: relative; 
  min-height: 36px;
}

.brand-icon { 
  width: var(--sidebar-icon-slot);
  min-width: var(--sidebar-icon-slot);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0; 
}

.brand-text { 
  flex: 1; 
  overflow: hidden; 
}

.brand-logo { 
  font-size: 1.8rem; 
  font-weight: 800; 
  letter-spacing: 3px; 
  color: var(--color-lunar-cyan); 
  white-space: nowrap; 
}

.brand-copy { 
  font-size: 1.2rem; 
  color: var(--color-text-tertiary); 
  white-space: nowrap; 
  margin-top: 2px; 
}

.collapse-btn {
  position: absolute; 
  right: -4px; 
  top: 50%; 
  transform: translateY(-50%);
  color: var(--color-text-tertiary) !important;
  opacity: 0; 
  transition: opacity 0.18s;
}

.sidebar:hover 
.collapse-btn { 
  opacity: 1; 
}

.sidebar-nav { 
  display: flex; 
  flex-direction: column; 
  gap: 3px; 
  flex: 1; 
}

.nav-item {
  display: flex; 
  align-items: center; 
  gap: var(--sidebar-item-gap);
  padding: 10px var(--sidebar-item-padding-x); 
  border-radius: 10px;
  color: var(--color-text-secondary);
  transition: background 0.15s, color 0.15s;
  white-space: nowrap; 
  overflow: hidden;
  position: relative;
}

.sidebar--collapsed 
.nav-item {
  justify-content: flex-start;
}

.nav-item:hover { 
  color: var(--color-text-primary); 
  background: rgba(255,255,255,0.06); 
}

.active-link { 
  color: #13c2c2 !important; 
  background: rgba(19,194,194,0.1) !important; 
}

.active-link .nav-icon { 
  filter: drop-shadow(0 0 5px rgba(19,194,194,0.55)); 
}

.nav-icon { 
  width: var(--sidebar-icon-slot);
  min-width: var(--sidebar-icon-slot);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0; 
}

.nav-label { 
  font-size: 1.0rem; 
}

.nav-badge { 
  margin-left: auto; 
}

.sidebar-resizer {
  position: absolute;
  top: 0;
  right: 0;
  width: 14px;
  height: 100%;
  cursor: col-resize;
  opacity: 0;
  transition: opacity 0.18s ease;
}

.sidebar-resizer::after {
  content: '';
  position: absolute;
  top: 50%;
  right: 5px;
  transform: translateY(-50%);
  width: 3px;
  height: 72px;
  border-radius: 999px;
  background: rgba(140, 230, 255, 0.72);
  box-shadow: 0 0 18px rgba(140, 230, 255, 0.24);
}

.sidebar:hover 
.sidebar-resizer
.sidebar--resizing 
.sidebar-resizer {
  opacity: 1;
}

.fade-text-enter-active
.fade-text-leave-active { 
  transition: opacity 0.15s; 
}

.fade-text-enter-from
.fade-text-leave-to { 
  opacity: 0; 
}
</style>
