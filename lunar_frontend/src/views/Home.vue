<template>
  <section class="page-home">
    <div class="hero-card glass-effect animate-fade-in">
      <div class="hero-text">
        <h1 class="text-gradient">LUNAR 交互式遗忘平台</h1>
        <p>
          基于 <strong>LUNAR 方法</strong> 与 <strong>PISTOL 结构化样例</strong>
          的完整前后端复现系统。它把固定模型、固定数据资源、实验创建、遗忘训练、评估归档和推理验证串成了一条可操作的工作流。
        </p>
        <div class="hero-actions">
          <el-button size="large" color="#722ED1" @click="goTo('/tech')">技术方法讲解</el-button>
          <el-button size="large" color="#13C2C2" @click="goTo('/training')">开始复现</el-button>
        </div>
      </div>

      <div class="hero-stats">
        <div
          v-for="stat in stats"
          :key="stat.label"
          class="stat-item stat-item--interactive"
          @click="goTo(stat.route)"
        >
          <div class="stat-value" :style="{ color: stat.color }">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </div>
      </div>
    </div>

    <div class="grid-panel">
      <div
        v-for="(step, index) in steps"
        :key="step.title"
        class="step-quick-card animate-fade-in"
        @click="goTo(step.route)"
      >
        <div class="sqc-index" :style="{ background: step.color }">{{ index + 1 }}</div>
        <div class="sqc-icon">
          <el-icon :size="28" :style="{ color: step.color }"><component :is="step.icon" /></el-icon>
        </div>
        <h3>{{ step.title }}</h3>
        <p>{{ step.desc }}</p>
        <div class="sqc-action">{{ step.action }} →</div>
      </div>
    </div>

  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Cpu, Document, TrendCharts, DataAnalysis } from '@element-plus/icons-vue'

import { listEvaluations } from '@/api/evaluation'
import { listExperiments } from '@/api/experiments'
import { listModels } from '@/api/models'

const router = useRouter()

const stats = ref([
  { label: '已登记模型', value: '0', color: '#38bdf8', route: '/models' },
  { label: '内置数据资源', value: '4', color: '#a78bfa', route: '/datasets' },
  { label: '实验总数', value: '0', color: '#f59e0b', route: '/experiments' },
  { label: '评估记录', value: '0', color: '#22c55e', route: '/evaluation' },
])

const modelsTotal = ref(0)
const experimentsTotal = ref(0)
const evaluationsTotal = ref(0)

const steps = [
  {
    title: '认识数据集',
    desc: '先看两套 PISTOL 主样例和 harmful、unverified 两类辅助锚点如何分工。',
    action: '进入数据集页',
    route: '/datasets',
    color: '#38bdf8',
    icon: Document,
  },
  {
    title: '挑选模型基座',
    desc: '浏览四个固定模型家族，并确认已经产出的 LUNAR 模型登记情况。',
    action: '查看模型',
    route: '/models',
    color: '#8b5cf6',
    icon: Cpu,
  },
  {
    title: '创建与运行实验',
    desc: '在工作台填写实验参数，创建实验并直接启动遗忘训练。',
    action: '打开工作台',
    route: '/training',
    color: '#14b8a6',
    icon: TrendCharts,
  },
  {
    title: '评估并归档结果',
    desc: '查看已有实验和评估记录，回收训练结果并追踪效果。',
    action: '查看结果',
    route: '/evaluation',
    color: '#22c55e',
    icon: DataAnalysis,
  },
]

const goTo = (path) => router.push(path)

const fetchModelsCount = async () => {
  try {
    const response = await listModels({ page: 1, page_size: 10 })
    const models = response.items || []
    modelsTotal.value = Number(response.total ?? models.length)
    stats.value[0].value = String(modelsTotal.value)
  } catch {
    modelsTotal.value = 0
    stats.value[0].value = '0'
  }
}

const fetchExperimentsCount = async () => {
  try {
    const response = await listExperiments({ page: 1, page_size: 10 })
    const experiments = response.items || []
    experimentsTotal.value = Number(response.total ?? experiments.length)
    stats.value[2].value = String(experimentsTotal.value)
  } catch {
    experimentsTotal.value = 0
    stats.value[2].value = '0'
  }
}

const fetchEvaluationCount = async () => {
  try {
    const response = await listEvaluations({ page: 1, page_size: 10 })
    const evaluations = response.items || []
    evaluationsTotal.value = Number(response.total ?? evaluations.length)
    stats.value[3].value = String(evaluationsTotal.value)
  } catch {
    evaluationsTotal.value = 0
    stats.value[3].value = '0'
  }
}

const reloadHome = async () => {
  await Promise.all([
    fetchModelsCount(),
    fetchExperimentsCount(),
    fetchEvaluationCount(),
  ])
}

onMounted(reloadHome)
</script>

<style scoped>
.page-home {
  display: grid;
  gap: 32px;
  padding-left: 26px;
}

.hero-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 38px 44px;
  border-radius: 22px;
  gap: 28px;
  flex-wrap: wrap;
}

.hero-text h1 {
  font-size: 2.4rem;
  margin-bottom: 12px;
}

.hero-text p {
  color: var(--color-text-secondary);
  max-width: 600px;
  line-height: 1.8;
  margin-bottom: 22px;
}

.hero-actions {
  display: flex;
  gap: 14px;
}

.hero-stats {
  display: flex;
  gap: 28px;
}

.stat-item {
  text-align: center;
}

.stat-item--interactive {
  cursor: pointer;
  transition: transform 0.2s ease, opacity 0.2s ease;
}

.stat-item--interactive:hover {
  transform: translateY(-2px);
  opacity: 0.92;
}

.stat-value {
  font-size: 2.4rem;
  font-weight: 700;
  line-height: 1;
}

.stat-label {
  color: var(--color-text-secondary);
  margin-top: 6px;
  font-size: 0.9rem;
}

.grid-panel {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 22px;
}

.step-quick-card {
  padding: 22px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.06);
  cursor: pointer;
  transition: all 0.25s ease;
  position: relative;
  overflow: hidden;
}

.step-quick-card:hover {
  background: rgba(255, 255, 255, 0.08);
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.sqc-index {
  position: absolute;
  top: 14px;
  right: 14px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 700;
  color: #fff;
  opacity: 0.7;
}

.sqc-icon {
  margin-bottom: 14px;
}

.step-quick-card h3 {
  margin-bottom: 8px;
  color: var(--color-text-primary);
}

.step-quick-card p {
  color: var(--color-text-secondary);
  font-size: 0.88rem;
  line-height: 1.6;
  margin-bottom: 14px;
}

.sqc-action {
  font-size: 0.85rem;
  color: var(--color-lunar-cyan);
  font-weight: 500;
}
</style>
