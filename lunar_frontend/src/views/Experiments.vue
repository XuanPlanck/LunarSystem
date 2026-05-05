<template>
  <section>
    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-value">{{ total }}</div>
        <div class="stat-label">全部实验</div>
      </div>
      <div class="stat-card stat-running">
        <div class="stat-value">{{ runningCount }}</div>
        <div class="stat-label">运行中</div>
      </div>
      <div class="stat-card stat-done">
        <div class="stat-value">{{ completedCount }}</div>
        <div class="stat-label">已完成</div>
      </div>
    </div>

    <!-- 工具栏 -->
    <div class="toolbar">
      <el-select v-model="statusFilter" placeholder="全部状态" clearable size="small" style="width:140px">
        <el-option label="运行中" value="running" />
        <el-option label="已完成" value="completed" />
        <el-option label="失败" value="failed" />
        <el-option label="等待中" value="pending" />
      </el-select>
      <el-input
        v-model="searchKey" placeholder="搜索实验名称…" clearable size="small"
        style="width:220px" :prefix-icon="Search"
      />
      <el-button size="small" :icon="Refresh" :loading="loading" @click="reload">刷新</el-button>
    </div>

    <!-- 表格 -->
    <el-card class="panel-card">
      <el-table :data="filteredExperiments" stripe v-loading="loading" style="width:100%">
        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="expand-detail">
              <span><strong>模型：</strong>{{ row.model_name || '—' }}</span>
              <span><strong>数据名：</strong>{{ row.data_name || '—' }}</span>
              <span><strong>遗忘边标签：</strong>{{ Array.isArray(row.forget_edge) ? row.forget_edge.join(', ') : '—' }}</span>
              <span><strong>层索引：</strong>{{ Array.isArray(row.layer_modified) ? row.layer_modified.join(', ') : '—' }}</span>
              <span><strong>学习率：</strong>{{ row.lr ?? '—' }}</span>
              <span><strong>位置：</strong>{{ row.positions ?? '—' }}</span>
              <span><strong>轮数：</strong>{{ row.num_epochs ?? '—' }}</span>
              <span><strong>重定向系数：</strong>{{ Array.isArray(row.coeff_list) ? row.coeff_list.join(', ') : '—' }}</span>
              <span><strong>保存模型：</strong>{{ row.trained_model_path || '—' }}</span>
            </div>
            <pre class="result-json">{{ JSON.stringify(row, null, 2) }}</pre>
          </template>
        </el-table-column>
        <el-table-column prop="id" label="实验 ID" min-width="120" />
        <el-table-column prop="model_name" label="模型" min-width="150" />
        <el-table-column prop="data_name" label="数据名" min-width="120" />
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag
              :type="statusTagType(row.status)"
              :class="statusTagClass(row.status)"
              effect="dark"
              size="small"
            >
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="层" min-width="90">
          <template #default="{ row }">{{ Array.isArray(row.layer_modified) ? row.layer_modified.join(', ') : '—' }}</template>
        </el-table-column>
        <el-table-column label="系数" min-width="100">
          <template #default="{ row }">{{ Array.isArray(row.coeff_list) ? row.coeff_list.join(', ') : '—' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="耗时" width="130">
          <template #default="{ row }">{{ formatTime(getExperimentDuration(row)) }}</template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-row">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          @change="reload"
        />
      </div>
    </el-card>
  </section>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import { listExperiments } from '@/api/experiments'
import { statusColor as statusType, statusLabel, formatTime, formatDate } from '@/store/helpers'

const statusFilter = ref('')
const searchKey    = ref('')
const page         = ref(1)
const pageSize     = ref(10)
const experiments  = ref([])
const total        = ref(0)
const loading      = ref(false)
const clockTick    = ref(Date.now())
let clockTimer = null

const runningCount = computed(() => experiments.value.filter((item) => item.status === 'running').length)
const completedCount = computed(() => experiments.value.filter((item) => item.status === 'completed').length)

const filteredExperiments = computed(() => {
  let list = experiments.value
  if (statusFilter.value) list = list.filter(e => e.status === statusFilter.value)
  if (searchKey.value) {
    const kw = searchKey.value.toLowerCase()
    list = list.filter(e => [e.id, e.model_name, e.data_name, ...(e.forget_edge || [])].some((value) => String(value || '').toLowerCase().includes(kw)))
  }
  return list
})

const normalizeStatus = (status) => String(status || '').trim().toLowerCase()

const statusTagType = (status) => {
  const normalized = normalizeStatus(status)
  if (normalized === 'created') return 'info'
  return statusType(normalized)
}

const statusTagClass = (status) => {
  const normalized = normalizeStatus(status)
  if (normalized === 'running') return 'status-pill status-pill--running'
  if (normalized === 'completed') return 'status-pill status-pill--completed'
  if (normalized === 'failed') return 'status-pill status-pill--failed'
  return 'status-pill status-pill--pending'
}

const getExperimentDuration = (experiment) => {
  if (!experiment) return null

  const startTime = experiment.started_at || experiment.created_at
  if (!startTime) return null

  const startMs = new Date(startTime).getTime()
  if (!Number.isFinite(startMs)) return null

  const isFinished = ['completed', 'failed'].includes(experiment.status)
  const endMs = isFinished && experiment.completed_at
    ? new Date(experiment.completed_at).getTime()
    : clockTick.value

  if (!Number.isFinite(endMs)) return null
  return Math.max(0, (endMs - startMs) / 1000)
}

const startClock = () => {
  if (clockTimer) clearInterval(clockTimer)
  clockTick.value = Date.now()
  clockTimer = setInterval(() => {
    clockTick.value = Date.now()
  }, 1000)
}

const stopClock = () => {
  if (!clockTimer) return
  clearInterval(clockTimer)
  clockTimer = null
}

const reload = async () => {
  loading.value = true
  try {
    const res = await listExperiments({ page: page.value, page_size: pageSize.value })
    experiments.value = res.items ?? []
    total.value = res.total ?? experiments.value.length
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  startClock()
  reload()
})

onUnmounted(() => {
  stopClock()
})
</script>

<style scoped>
.stats-row { display: flex; gap: 14px; margin-bottom: 18px; flex-wrap: wrap; }
.stat-card {
  flex: 1; min-width: 100px;
  padding: 16px 18px;
  border-radius: 14px;
  background: rgba(44, 82, 130, 0.24);
  border: 1px solid rgba(120, 183, 255, 0.42);
  text-align: center;
}
.stat-running { border-color: rgba(250,150,40,0.52); background: rgba(250,150,40,0.16); }
.stat-done    { border-color: rgba(82,196,26,0.52);  background: rgba(82,196,26,0.16); }
.stat-value { font-size: 1.9rem; font-weight: 700; color: var(--color-text-primary); }
.stat-label { font-size: 0.78rem; color: var(--color-text-tertiary); margin-top: 4px; }
.toolbar { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; flex-wrap: wrap; }
.panel-card { border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); overflow: hidden; }
.pagination-row { display: flex; justify-content: flex-end; padding: 14px 0 2px; }
.expand-detail { display: flex; flex-wrap: wrap; gap: 12px 28px; padding: 10px 14px; font-size: 0.82rem; color: var(--color-text-secondary); }
.result-json { margin: 0; padding: 0 14px 14px; color: var(--color-text-secondary); white-space: pre-wrap; word-break: break-word; font-family: var(--font-family-code); font-size: 0.78rem; }

.status-pill { border: none; font-weight: 600; }
.status-pill--pending { background: rgba(120, 183, 255, 0.28); color: #dbeeff; }
.status-pill--running { background: rgba(250, 150, 40, 0.32); color: #ffe4bf; }
.status-pill--completed { background: rgba(82, 196, 26, 0.32); color: #ddf8cb; }
.status-pill--failed { background: rgba(245, 34, 45, 0.34); color: #ffd2d6; }
</style>
