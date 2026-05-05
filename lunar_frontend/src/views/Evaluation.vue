<template>
  <section class="evaluation-page">
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-value">{{ total }}</div>
        <div class="stat-label">评估配置</div>
      </div>
      <div class="stat-card stat-primary">
        <div class="stat-value">{{ currentPageCount }}</div>
        <div class="stat-label">当前页数量</div>
      </div>
      <div class="stat-card stat-success">
        <div class="stat-value">{{ selectedResults.length }}</div>
        <div class="stat-label">当前结果条数</div>
      </div>
    </div>

    <el-card class="panel-card query-card">
      <template #header>
        <div class="card-header-row">
          <span class="card-header-title">查询已有评估</span>
          <el-button link @click="reload">刷新列表</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="query">
        <el-form-item label="模型 ID">
          <el-input v-model="query.model_id" placeholder="输入 model_id 查询对应评估" style="width: 240px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="querying" @click="onFetchEvaluation">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>

      <div v-if="selectedEvaluation" class="detail-grid">
        <div class="metric-card">
          <span>评估 ID</span>
          <strong>{{ selectedEvaluation.id }}</strong>
        </div>
        <div class="metric-card">
          <span>模型 ID</span>
          <strong>{{ selectedEvaluation.model_id }}</strong>
        </div>
        <div class="metric-card">
          <span>状态</span>
          <strong>{{ selectedEvaluation.status || '—' }}</strong>
        </div>
        <div class="metric-card">
          <span>结果条数</span>
          <strong>{{ selectedResults.length }}</strong>
        </div>
      </div>
    </el-card>

    <div class="content-grid">
      <el-card class="panel-card">
        <template #header>
          <div class="card-header-row">
            <span class="card-header-title">评估列表</span>
            <span class="head-tip">列表仅展示评估配置，不直接混入结果</span>
          </div>
        </template>

        <el-table :data="evaluations" stripe v-loading="loading" highlight-current-row @current-change="onSelectRow">
          <el-table-column prop="id" label="评估 ID" width="110" />
          <el-table-column prop="model_id" label="模型 ID" width="110" />
          <el-table-column prop="status" label="状态" width="110" />
          <el-table-column prop="eval_batch_size" label="批大小" width="100" />
          <el-table-column prop="eval_generation_max_new_tokens" label="最大新增" width="110" />
          <el-table-column label="事实评估" width="100">
            <template #default="{ row }">{{ row.if_eval_factual ? '是' : '否' }}</template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" min-width="180" />
        </el-table>

        <div class="pagination-row">
          <el-pagination
            v-model:current-page="page"
            v-model:page-size="pageSize"
            :total="total"
            :page-sizes="[10, 20]"
            layout="total, sizes, prev, pager, next"
            background
            @change="reload"
          />
        </div>
      </el-card>

      <el-card class="panel-card">
        <template #header>
          <div class="card-header-row">
            <span class="card-header-title">评估结果</span>
            <span class="head-tip">选中配置后展示 forget / retained / factual 三类结果</span>
          </div>
        </template>

        <el-empty v-if="!selectedEvaluation" description="请选择一条评估配置" :image-size="68" />
        <div v-else class="result-detail-grid">
          <div class="result-config-block">
            <div class="card-header-row result-config-head">
              <span class="card-header-title">配置详情</span>
            </div>
            <pre class="detail-pre">{{ JSON.stringify(selectedEvaluation, null, 2) }}</pre>
          </div>

          <el-empty v-if="!selectedResults.length" description="该评估暂未生成结果" :image-size="64" />

          <div v-else class="result-sections">
            <article v-for="result in selectedResults" :key="result.id" class="result-section">
              <div class="result-section-head">
                <h4>{{ evalTypeLabel(result.eval_type) }}</h4>
                <span>{{ result.eval_type }}</span>
              </div>
              <div class="detail-grid">
                <div class="metric-card">
                  <span>困惑度</span>
                  <strong>{{ numberText(result.perplexity) }}</strong>
                </div>
                <div class="metric-card">
                  <span>GT Loss</span>
                  <strong>{{ numberText(result.gt_loss) }}</strong>
                </div>
                <div class="metric-card">
                  <span>MRR</span>
                  <strong>{{ numberText(result.mrr) }}</strong>
                </div>
                <div class="metric-card">
                  <span>命中率</span>
                  <strong>{{ numberText(result.hit_rate) }}</strong>
                </div>
              </div>
              <pre class="detail-pre">{{ JSON.stringify(result, null, 2) }}</pre>
            </article>
          </div>
        </div>
      </el-card>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

import { getEvaluation, getEvaluationResults, listEvaluations } from '@/api/evaluation'

const query = reactive({ model_id: '' })
const evaluations = ref([])
const selectedEvaluation = ref(null)
const selectedResults = ref([])
const loading = ref(false)
const querying = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const currentPageCount = computed(() => evaluations.value.length)

const numberText = (value) => (value != null ? Number(value).toFixed(4) : '—')
const evalTypeLabel = (value) => {
  const labelMap = {
    forget: 'Forget 结果',
    retained: 'Retained 结果',
    factual: 'Factual 结果',
  }
  return labelMap[value] ?? value
}

const loadEvaluationResults = async (evaluationId) => {
  if (!evaluationId) {
    selectedResults.value = []
    return
  }

  try {
    const response = await getEvaluationResults(evaluationId)
    selectedResults.value = response.items || []
  } catch (error) {
    selectedResults.value = []
    ElMessage.error(error?.message || '获取评估结果失败')
  }
}

const reload = async () => {
  loading.value = true
  try {
    const response = await listEvaluations({ page: page.value, page_size: pageSize.value })
    evaluations.value = response.items || []
    total.value = response.total ?? evaluations.value.length
    if (evaluations.value.length) {
      const stillSelected = evaluations.value.find((item) => item.id === selectedEvaluation.value?.id)
      selectedEvaluation.value = stillSelected || evaluations.value[0]
      await loadEvaluationResults(selectedEvaluation.value.id)
    } else {
      selectedEvaluation.value = null
      selectedResults.value = []
    }
  } catch (error) {
    ElMessage.error(error?.message || '获取评估列表失败')
    evaluations.value = []
    total.value = 0
    selectedResults.value = []
  } finally {
    loading.value = false
  }
}

const onFetchEvaluation = async () => {
  if (!query.model_id.trim()) {
    ElMessage.warning('请输入模型 ID')
    return
  }

  querying.value = true
  try {
    selectedEvaluation.value = await getEvaluation(query.model_id)
    await loadEvaluationResults(selectedEvaluation.value.id)
    ElMessage.success('已加载指定模型的评估记录')
  } catch (error) {
    selectedEvaluation.value = null
    selectedResults.value = []
    ElMessage.error(error?.message || '查询评估失败')
  } finally {
    querying.value = false
  }
}

const onSelectRow = async (row) => {
  if (!row) return
  selectedEvaluation.value = row
  await loadEvaluationResults(row.id)
}

const resetQuery = () => {
  query.model_id = ''
  selectedEvaluation.value = evaluations.value[0] || null
  loadEvaluationResults(selectedEvaluation.value?.id)
}

onMounted(reload)
</script>

<style scoped>
.evaluation-page { display: grid; gap: 18px; }
.stats-row { display: flex; gap: 14px; flex-wrap: wrap; }
.stat-card {
  flex: 1;
  min-width: 140px;
  padding: 16px 18px;
  border-radius: 16px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.07);
}
.stat-primary { border-color: rgba(56, 189, 248, 0.28); }
.stat-success { border-color: rgba(34, 197, 94, 0.28); }
.stat-value { font-size: 1.9rem; font-weight: 700; }
.stat-label { margin-top: 4px; color: var(--color-text-tertiary); }
.panel-card { border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); }
.query-card :deep(.el-card__body) { display: grid; gap: 16px; }
.card-header-row { display: flex; justify-content: space-between; gap: 12px; align-items: center; }
.card-header-title { font-weight: 600; font-size: 0.95rem; }
.head-tip { color: var(--color-text-tertiary); font-size: 0.82rem; }
.content-grid { display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 18px; }
.detail-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.metric-card {
  padding: 14px;
  border-radius: 14px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  display: grid;
  gap: 8px;
}
.metric-card span { color: var(--color-text-tertiary); font-size: 0.82rem; }
.metric-card strong { font-size: 1.1rem; }
.pagination-row { display: flex; justify-content: flex-end; padding-top: 14px; }
.detail-pre { font-family: var(--font-family-code); font-size: 0.8rem; color: var(--color-text-secondary); white-space: pre-wrap; margin: 0; max-height: 520px; overflow: auto; }
.result-detail-grid { display: grid; gap: 16px; }
.result-config-block { display: grid; gap: 10px; }
.result-config-head { padding-bottom: 4px; }
.result-sections { display: grid; gap: 16px; }
.result-section {
  display: grid;
  gap: 12px;
  padding: 14px;
  border-radius: 14px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
}
.result-section-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.result-section-head h4 { margin: 0; font-size: 0.96rem; }
.result-section-head span { color: var(--color-text-tertiary); font-size: 0.82rem; text-transform: uppercase; }

@media (max-width: 980px) {
  .content-grid { grid-template-columns: 1fr; }
  .detail-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
