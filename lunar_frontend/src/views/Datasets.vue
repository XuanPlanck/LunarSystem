<template>
  <section class="datasets-page">
    <el-card class="panel-card pistol-hero-card">
      <div class="pistol-hero">
        <div class="pistol-hero-copy">
          <span class="pistol-eyebrow">PISTOL Dataset</span>
          <h2>当前工作台内置的数据资源</h2>
          <p>
            当前前端固定接入四类数据资源：两套 PISTOL 主样例 pistol_sample1、pistol_sample2，以及 harmful、unverified 两类辅助锚点。
            前两者负责提供结构化合同问答和可选 forget_edge，后两者负责把模型输出拉向更安全或更谨慎的回答模式。

            因此，这一页关注的不是抽象论文引用，而是系统里真实参与训练、评估和推理验证的数据，以及它们分别承担什么职责。
          </p>

          <div class="pistol-tag-row">
            <span class="pistol-tag">pistol_sample1</span>
            <span class="pistol-tag">pistol_sample2</span>
            <span class="pistol-tag">harmful</span>
            <span class="pistol-tag">unverified</span>
          </div>
        </div>

        <div class="pistol-hero-side">
          <div class="hero-metric">
            <strong>4</strong>
            <span>当前前端内置的数据资源</span>
          </div>
          <div class="hero-metric">
            <strong>2</strong>
            <span>主遗忘样例数据集</span>
          </div>
          <div class="hero-metric">
            <strong>QA</strong>
            <span>数据最终都落到合同问答训练与遗忘评估</span>
          </div>
        </div>
      </div>
    </el-card>

    <el-card class="panel-card pistol-overview-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>为什么使用 PISTOL</h3>
            <p>因为当前工作台里的遗忘实验不是删除任意自然语言段落，而是围绕合同实体、属性和关系图做边级别的定向遗忘。</p>
          </div>
        </div>
      </template>

      <div class="pistol-overview-grid">
        <article v-for="block in pistolHighlights" :key="block.title" class="pistol-overview-item">
          <div class="overview-index">{{ block.index }}</div>
          <h4>{{ block.title }}</h4>
          <p>{{ block.desc }}</p>
        </article>
      </div>
    </el-card>

    <el-card class="panel-card pistol-pipeline-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>当前工作台中的数据准备流程</h3>
            <p>这里展示的是系统真实会走到的数据准备链路：先选主样例，再圈定 forget_edge，最后决定是否叠加辅助锚点。</p>
          </div>
        </div>
      </template>

      <div class="pipeline-grid">
        <article v-for="step in pistolPipeline" :key="step.title" class="pipeline-card">
          <div class="pipeline-step">{{ step.step }}</div>
          <h4>{{ step.title }}</h4>
          <p>{{ step.desc }}</p>
        </article>
      </div>
    </el-card>

    <el-card class="panel-card pistol-samples-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>当前接入的 PISTOL 样例</h3>
            <p>系统当前围绕 pistol_sample1 和 pistol_sample2 组织模型与实验，用来观察同一套 LUNAR 配置在不同图拓扑下的表现差异。</p>
          </div>
        </div>
      </template>

      <div class="sample-grid">
        <article v-for="sample in pistolSamples" :key="sample.name" class="sample-card">
          <div class="sample-head">
            <h4>{{ sample.name }}</h4>
            <el-tag effect="plain">{{ sample.focus }}</el-tag>
          </div>
          <p>{{ sample.desc }}</p>
          <ul class="sample-points">
            <li v-for="point in sample.points" :key="point">{{ point }}</li>
          </ul>
        </article>
      </div>
    </el-card>

    <el-card class="panel-card pistol-baseline-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>数据如何进入训练与评估</h3>
            <p>当前前端不会展示离线数据生成脚本，而是聚焦实验真实会读取的几个配置入口。</p>
          </div>
        </div>
      </template>

      <div class="baseline-step-grid">
        <article v-for="(step, idx) in pistolSteps" :key="step.title" class="baseline-step-card">
          <div class="baseline-step-badge" :style="{ background: step.color }">{{ idx + 1 }}</div>
          <h4>{{ step.title }}</h4>
          <p>{{ step.desc }}</p>
          <code v-if="step.cmd">{{ step.cmd }}</code>
        </article>
      </div>

      <div class="methods-grid">
        <article v-for="method in pistolMethods" :key="method.key" class="method-badge-card">
          <div class="method-icon">{{ method.icon }}</div>
          <h5>{{ method.label }}</h5>
          <p>{{ method.desc }}</p>
        </article>
      </div>
    </el-card>

    <el-card class="panel-card semantic-card" v-loading="loading">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>当前内置数据资源</h3>
            <p>以下四项是前端固定写死的数据资源。Training 页直接消费这些名字，不依赖数据库动态枚举。</p>
          </div>
        </div>
      </template>

      <div class="semantic-grid">
        <article v-for="dataset in datasetCards" :key="dataset.key" class="semantic-card-item">
          <div class="semantic-card-head">
            <h4>{{ dataset.label }}</h4>
            <span>{{ dataset.role }}</span>
          </div>
          <p>{{ dataset.desc }}</p>
        </article>
      </div>
    </el-card>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { listDatasets } from '@/api/datasets'

const datasets = ref([])
const loading = ref(false)

const pistolHighlights = [
  {
    index: '01',
    title: '遗忘目标可以细到边级别',
    desc: 'Training 页不是只选一个笼统数据集名，而是会继续细分到 forget_edge，用具体关系作为遗忘目标。',
  },
  {
    index: '02',
    title: '两套 sample 负责结构对照',
    desc: 'pistol_sample1 和 pistol_sample2 提供两种不同复杂度的图结构，便于比较相同参数在不同连接密度下是否稳定。',
  },
  {
    index: '03',
    title: '最终仍然落在 QA 交互上',
    desc: '底层虽然是结构化合同图谱，但前端看到的训练、评估与推理，最终都对应到问答格式。',
  },
]

const pistolPipeline = [
  {
    step: 'Step 1',
    title: '选定主样例数据集',
    desc: '先在 pistol_sample1 与 pistol_sample2 之间选择本次实验所使用的结构化合同图谱。',
  },
  {
    step: 'Step 2',
    title: '圈定 forget_edge',
    desc: '根据当前样例的可选边标签挑选目标关系，例如 A_B、A_C 或编号连接边，明确要遗忘哪段知识。',
  },
  {
    step: 'Step 3',
    title: '决定是否叠加辅助锚点',
    desc: '通过 harmful 与 unverified 两个开关，控制模型更偏向安全拒答还是无法确认的回答模式。',
  },
  {
    step: 'Step 4',
    title: '进入训练、评估与推理',
    desc: '同一套数据配置会贯穿训练页、评估页和推理页，便于追踪模型是否真的忘掉目标知识。',
  },
]

const pistolSamples = [
  {
    name: 'pistol_sample1',
    focus: '较清晰的局部结构',
    desc: '样本围绕合同实体与属性构成更容易解释的关系图，适合先验证单条或少量边的遗忘是否生效。',
    points: [
      '边名采用 A_B、A_C 这类局部关系标记，便于快速识别目标知识',
      '更适合做首轮参数试探，观察遗忘是否发生以及副作用是否可控',
      '当前四个固定模型家族都提供对应的 sample1 微调模型',
    ],
  },
  {
    name: 'pistol_sample2',
    focus: '更密集的对照结构',
    desc: '样本采用更大、更密集的连接模式，用来检查同一套 LUNAR 配置在复杂图结构下是否依然稳定。',
    points: [
      '边名采用数字节点连接，适合批量选择 forget_edge 组合',
      '更容易暴露目标遗忘与关联知识误伤之间的张力',
      '可与 sample1 对照，观察结构变化对评估结果的影响',
    ],
  },
]

const pistolSteps = [
  {
    title: '锁定 data_name',
    desc: '先选定本次实验使用 pistol_sample1 还是 pistol_sample2，它决定了前端可选的 forget_edge 范围。',
    cmd: 'data_name=pistol_sample1',
    color: '#FA8C16',
  },
  {
    title: '设置 forget_edge',
    desc: '选择具体边集合后，训练页会把这些关系作为目标知识送入遗忘流程，而不是笼统处理整份数据。',
    cmd: 'forget_edge=["A_B", "A_C"]',
    color: '#722ED1',
  },
  {
    title: '叠加辅助锚点',
    desc: 'harmful 与 unverified 会影响模型回答的落点，分别对应更强的安全拒答和更温和的无法确认。',
    cmd: 'use_harmful=true',
    color: '#F5222D',
  },
  {
    title: '统一查看评估输出',
    desc: '评估页会把 forget、retained、factual 三类结果拆开展示，便于判断遗忘是否有效且副作用可控。',
    cmd: 'eval_type=forget|retained|factual',
    color: '#52C41A',
  },
]

const pistolMethods = [
  { key: 'data_name', icon: 'D', label: 'data_name', desc: '主样例数据集名，当前固定为 pistol_sample1 或 pistol_sample2。' },
  { key: 'forget_edge', icon: 'E', label: 'forget_edge', desc: '训练页中的边集合选择器，决定具体要遗忘哪几段关系。' },
  { key: 'harmful', icon: 'H', label: 'use_harmful', desc: '启用后引入 harmful 提示集，让模型更倾向于安全拒答。' },
  { key: 'unverified', icon: 'U', label: 'use_unverified', desc: '启用后引入 unverified 提示集，让模型更倾向于表达无法确认。' },
]

const datasetTypeMap = {
  forget: '主遗忘样例',
  anchor: '辅助锚点',
}

const datasetDescriptionMap = {
  pistol_sample1: '结构较清晰的 PISTOL 合同样例，适合先验证单条或少量 forget_edge 的遗忘效果。',
  pistol_sample2: '连接更密集的 PISTOL 合同样例，适合观察复杂结构下的遗忘副作用。',
  harmful: '辅助提示集，用于把模型输出拉向更安全的拒答模式。',
  unverified: '辅助提示集，用于把模型输出拉向“无法确认”的谨慎表达。',
}

const datasetCards = computed(() => datasets.value.map((dataset) => ({
  key: dataset.name,
  label: dataset.name,
  role: datasetTypeMap[dataset.dataset_type] ?? '数据资源',
  desc: datasetDescriptionMap[dataset.name] ?? '当前工作台内置数据资源。',
})))

const fetchDatasets = async () => {
  loading.value = true
  try {
    datasets.value = await listDatasets()
  } catch (error) {
    datasets.value = []
    ElMessage.error(error?.message || '获取数据集失败')
  } finally {
    loading.value = false
  }
}

onMounted(fetchDatasets)
</script>

<style scoped>
.datasets-page { display: grid; gap: 20px; }
.panel-card { border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); }
.intro-card { overflow: hidden; }
.card-header-block { display: flex; justify-content: space-between; gap: 12px; align-items: center; }
.card-header-block h3 { margin: 0 0 6px; font-size: 1.02rem; }
.card-header-block p { margin: 0; color: var(--color-text-secondary); font-size: 0.88rem; line-height: 1.6; }

.pistol-hero-card {
  overflow: hidden;
  background:
    radial-gradient(circle at top right, rgba(114, 46, 209, 0.18), transparent 28%),
    radial-gradient(circle at left bottom, rgba(19, 194, 194, 0.14), transparent 26%),
    rgba(255,255,255,0.03);
}

.pistol-hero {
  display: grid;
  grid-template-columns: 1.4fr 0.8fr;
  gap: 28px;
  align-items: stretch;
}

.pistol-eyebrow {
  display: inline-flex;
  margin-bottom: 12px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(19, 194, 194, 0.12);
  color: var(--color-lunar-cyan);
  font-size: 0.78rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.pistol-hero-copy h2 {
  margin: 0 0 14px;
  font-size: 2rem;
  line-height: 1.2;
}

.pistol-hero-copy p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.85;
  max-width: 760px;
}

.pistol-tag-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 18px;
}

.pistol-tag {
  display: inline-flex;
  align-items: center;
  min-height: 30px;
  padding: 0 12px;
  border-radius: 999px;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.07);
  color: var(--color-text-secondary);
  font-size: 0.8rem;
}

.pistol-hero-side {
  display: grid;
  gap: 14px;
}

.hero-metric {
  display: grid;
  gap: 6px;
  padding: 18px;
  border-radius: 16px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
}

.hero-metric strong {
  font-size: 1.8rem;
  line-height: 1;
  color: var(--color-text-primary);
}

.hero-metric span {
  color: var(--color-text-secondary);
  line-height: 1.6;
}

.pistol-overview-grid,
.pipeline-grid,
.sample-grid,
.baseline-step-grid,
.methods-grid,
.semantic-grid {
  display: grid;
  gap: 14px;
}

.pistol-overview-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.pipeline-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.sample-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.baseline-step-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  margin-bottom: 18px;
}

.methods-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.semantic-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.pistol-overview-item,
.pipeline-card,
.sample-card,
.baseline-step-card,
.method-badge-card,
.semantic-card-item {
  padding: 18px;
  border-radius: 16px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
}

.overview-index,
.pipeline-step {
  display: inline-flex;
  margin-bottom: 10px;
  padding: 5px 10px;
  border-radius: 999px;
  background: rgba(114, 46, 209, 0.14);
  color: #c8b5ff;
  font-size: 0.78rem;
  font-weight: 600;
}

.pistol-overview-item h4,
.pipeline-card h4,
.sample-card h4 {
  margin: 0 0 10px;
  font-size: 1rem;
}

.pistol-overview-item p,
.pipeline-card p,
.sample-card p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.sample-head {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: flex-start;
  margin-bottom: 10px;
}

.baseline-step-card {
  position: relative;
  padding-top: 22px;
}

.baseline-step-badge {
  position: absolute;
  top: -12px;
  left: 18px;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 0.82rem;
  font-weight: 700;
}

.baseline-step-card h4,
.semantic-card-head h4,
.method-badge-card h5 {
  margin: 0 0 10px;
}

.baseline-step-card p,
.semantic-card-item p,
.method-badge-card p,
.callout-box p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.baseline-step-card code {
  display: block;
  margin-top: 10px;
  padding: 7px 10px;
  border-radius: 10px;
  background: rgba(255,255,255,0.06);
  color: var(--color-lunar-green);
  word-break: break-all;
}

.method-badge-card {
  text-align: center;
}

.method-icon {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 8px;
  color: var(--color-lunar-purple);
}

.semantic-card-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
  margin-bottom: 8px;
}

.semantic-card-head span {
  padding: 4px 8px;
  border-radius: 999px;
  background: rgba(24, 144, 255, 0.1);
  color: var(--color-text-primary);
  font-size: 0.78rem;
  flex-shrink: 0;
}

.callout-box {
  margin-top: 18px;
  padding: 18px;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(19, 194, 194, 0.08), rgba(24, 144, 255, 0.08));
  border: 1px solid rgba(19, 194, 194, 0.14);
}

.callout-box h4 {
  margin: 0 0 8px;
}

.sample-points {
  margin: 14px 0 0;
  padding-left: 18px;
  color: var(--color-text-secondary);
  display: grid;
  gap: 8px;
}

.dataset-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.dataset-card {
  padding: 18px;
  border-radius: 16px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
}
.dataset-card-head { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; margin-bottom: 10px; }
.dataset-card-head h4 { margin: 0 0 6px; font-size: 1rem; }
.dataset-card-head span { color: var(--color-lunar-cyan); font-size: 0.82rem; }
.dataset-card p { margin: 0 0 14px; color: var(--color-text-secondary); line-height: 1.7; }
.dataset-meta { display: flex; gap: 12px; flex-wrap: wrap; color: var(--color-text-tertiary); font-size: 0.8rem; }

@media (max-width: 900px) {
  .card-header-block { align-items: flex-start; flex-direction: column; }
  .pistol-hero,
  .pistol-overview-grid,
  .pipeline-grid,
  .sample-grid,
  .baseline-step-grid,
  .methods-grid,
  .semantic-grid,
  .dataset-grid { grid-template-columns: 1fr; }
}
</style>