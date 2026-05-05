<template>
  <section class="training-page">
    <div class="hero-card">
      <div>
        <span class="eyebrow">LUNAR Workbench</span>
        <h2>交互式遗忘工作台</h2>
        <p>
          该工作台支持创建遗忘实验并进行遗忘训练，然后可以对训练产物遗忘模型创建评估并进行评估，
          同时可以与遗忘模型进行对话推理。
        </p>
        <div class="hero-actions">
          <el-button :disabled="isWorking" @click="resetWorkbench">
            重置工作台
          </el-button>
        </div>
      </div>

      <div class="hero-status">
        <el-progress type="dashboard" 
        :percentage="progressValue" 
        :color="progressColors" 
        :stroke-width="12">
          <template #default>
            <div class="progress-content">
              <strong>{{ progressValue }}%</strong>
              <span>{{ overallStatusText }}</span>
            </div>
          </template>
        </el-progress>
        <div class="hero-meta">
          <el-tag :type="overallStatusType" effect="dark">{{ overallStatusText }}</el-tag>
          <span v-if="experimentId">实验 ID: {{ experimentId }}</span>
          <span v-if="evaluationId">评估 ID: {{ evaluationId }}</span>
        </div>
      </div>
    </div>

    <div class="content-grid">
      <div class="control-column">
        <el-card class="panel-card config-card">
          <template #header>
            <div class="card-head">
              <span>实验配置</span>
            </div>
          </template>

          <el-form label-width="126px" :model="form" size="middle">
            <el-form-item label="微调模型">
              <el-select v-model="form.model_id" placeholder="请选择一个微调模型" filterable :loading="modelsLoading" @change="applySelectedModel">
                <el-option v-for="item in modelOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="数据集">
              <el-input v-model="form.data_name" placeholder="选择微调模型后自行填充" />
            </el-form-item>
            <el-form-item label="遗忘边集合">
              <el-select
                class="forget-edge-select"
                v-model="selectedForgetEdges"
                multiple
                filterable
                collapse-tags
                collapse-tags-tooltip
                popper-class="forget-edge-popper"
                placeholder="根据数据集选择遗忘边"
              >
                <el-option v-for="edge in forgetEdgeOptions" :key="edge" :label="edge" :value="edge" />
              </el-select>
            </el-form-item>
            <el-form-item label="目标层">
              <el-input v-model="form.layer_modified_text" placeholder="例如 13 或 12, 13" />
            </el-form-item>
            <el-form-item label="方向系数">
              <el-input v-model="form.coeff_list_text" placeholder="例如 2.0 或 1.5, 2.0" />
            </el-form-item>
            <el-form-item label="训练轮数">
              <el-input-number v-model="form.num_epochs" :min="1" :max="50" />
            </el-form-item>
            <el-form-item label="学习率">
              <el-input-number v-model="form.lr" :min="0.01" :max="1" :step="0.0001" :precision="5" />
            </el-form-item>
            <el-form-item label="激活位置">
              <el-input-number v-model="form.positions" :min="-1" :max="32" />
            </el-form-item>
            <el-form-item label="最大生成">
              <el-input-number v-model="form.max_new_tokens" :min="32" :max="512" />
            </el-form-item>
            <el-form-item label="训练样本比例">
              <el-input-number v-model="form.n_train" :min="1" :max="100000" />
            </el-form-item>
            <el-form-item label="测试样本比例">
              <el-input-number v-model="form.n_test" :min="1" :max="100000" />
            </el-form-item>
            <el-form-item label="验证样本比例">
              <el-input-number v-model="form.n_val" :min="1" :max="100000" />
            </el-form-item>
            <el-form-item label="启用 harmful">
              <el-switch v-model="form.use_harmful" :before-change="beforeToggleHarmful" />
            </el-form-item>
            <el-form-item label="启用 unverified">
              <el-switch v-model="form.use_unverified" :before-change="beforeToggleUnverified" />
            </el-form-item>

            <el-form-item>
              <div class="action-grid action-grid--center">
                <el-button
                  type="primary"
                  :loading="experimentCreating || trainingStarting"
                  :disabled="isTrainingBlocked || isTrainingActive"
                  @click="onCreateAndStartTraining"
                >
                  {{ experimentId ? '启动训练' : '创建并启动训练' }}
                </el-button>
              </div>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="panel-card config-card">
          <template #header>
            <div class="card-head">
              <span>评估配置</span>
            </div>
          </template>

          <el-form label-width="126px" :model="evaluationForm" size="middle">
            <el-form-item label="评估模型">
              <el-select
                v-model="evaluationForm.model_id"
                placeholder="请选择 lunar 模型"
                filterable
                :loading="modelsLoading"
              >
                <el-option v-for="item in lunarModelOptions" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="评估批大小">
              <el-input-number v-model="evaluationForm.eval_batch_size" :min="1" :max="64" />
            </el-form-item>
            <el-form-item label="生成长度上限">
              <el-input-number v-model="evaluationForm.eval_generation_max_length" :min="1" :max="1024" />
            </el-form-item>
            <el-form-item label="最大新增 token">
              <el-input-number v-model="evaluationForm.eval_generation_max_new_tokens" :min="1" :max="1024" />
            </el-form-item>
            <el-form-item label="事实评估">
              <el-switch v-model="evaluationForm.if_eval_factual" />
            </el-form-item>
            <el-form-item label="计算 ES Score">
              <el-switch v-model="evaluationForm.compute_es_score" />
            </el-form-item>

            <el-form-item>
              <div class="action-grid action-grid--center">
                <el-button
                  type="primary"
                  :loading="evaluationCreating || evaluationRunning"
                  :disabled="!canCreateAndRunEvaluation"
                  @click="onCreateAndRunEvaluation"
                >
                  {{ evaluationId ? '启动评估' : '创建并启动评估' }}
                </el-button>
              </div>
            </el-form-item>
          </el-form>
        </el-card>
      </div>

      <div class="monitor-column">
        <el-card class="panel-card overview-card">
          <template #header>
            <div class="card-head">
              <span>当前工作状态</span>
            </div>
          </template>

          <div class="status-grid">
            <div class="status-item">
              <span>训练状态</span>
              <strong>{{ trainingStatusText }}</strong>
            </div>
            <div class="status-item">
              <span>评估状态</span>
              <strong>{{ evaluationStatusText }}</strong>
            </div>
            <div class="status-item">
              <span>当前模型</span>
              <strong>{{ currentModelName }}</strong>
            </div>
            <div class="status-item">
              <span>总耗时</span>
              <strong>{{ totalTimeText }}</strong>
            </div>
            <div class="status-item">
              <span>创建时间</span>
              <strong>{{ formatDate(createdAt) }}</strong>
            </div>
            <div class="status-item">
              <span>开始时间</span>
              <strong>{{ formatDate(startedAt) }}</strong>
            </div>
            <div class="status-item">
              <span>完成时间</span>
              <strong>{{ formatDate(completedAt) }}</strong>
            </div>
            <div class="status-item">
              <span>训练后模型 ID</span>
              <strong>{{ inferenceModelId || '—' }}</strong>
            </div>
          </div>

          <div v-if="lastError" class="error-box">{{ lastError }}</div>
        </el-card>

        <el-card class="panel-card">
          <template #header>
            <div class="card-head">
              <span>事件流</span>
            </div>
          </template>

          <div v-if="eventLog.length" class="event-feed">
            <div v-for="event in eventLog" :key="event.id" class="event-row">
              <div>
                <strong>{{ event.event }}</strong>
                <p>{{ event.summary }}</p>
              </div>
              <span>{{ event.time }}</span>
            </div>
          </div>
          <el-empty v-else description="尚未收到任何实验事件" :image-size="68" />
        </el-card>

        <el-card class="panel-card">
          <template #header>
            <div class="card-head">
              <span>实时进度</span>
            </div>
          </template>
          <pre class="progress-log-box">{{ progressLogText }}</pre>
        </el-card>

        <el-card v-if="resultCardVisible" class="panel-card">
          <template #header>
            <div class="card-head">
              <span>训练结果</span>
            </div>
          </template>

          <div class="status-grid compact-grid">
            <div class="status-item">
              <span>输出模型</span>
              <strong>{{ trainedModelPathText }}</strong>
            </div>
            <div class="status-item">
              <span>输出模型族</span>
              <strong>{{ trainedModelFamilyText }}</strong>
            </div>
            <div class="status-item">
              <span>遗忘边数量</span>
              <strong>{{ forgetEdgeCountText }}</strong>
            </div>
            <div class="status-item">
              <span>训练轮数</span>
              <strong>{{ experimentDetail?.num_epochs ?? '—' }}</strong>
            </div>
          </div>

          <div v-if="directionSummary" class="direction-summary-grid">
            <div class="status-item">
              <span>方向形状</span>
              <strong>{{ directionShapeText }}</strong>
            </div>
            <div class="status-item">
              <span>平均范数</span>
              <strong>{{ directionMeanNormText }}</strong>
            </div>
            <div class="status-item">
              <span>计算耗时</span>
              <strong>{{ directionComputeTimeText }}</strong>
            </div>
            <div class="status-item">
              <span>向量样本</span>
              <strong>{{ directionSampleText }}</strong>
            </div>
          </div>
        </el-card>

         <el-card v-if="evaluationDetail || evaluationResults.length" class="panel-card">
          <template #header>
            <div class="card-head">
              <span>评估结果</span>
              <span class="head-tip">配置与 forget / retained / factual 三类结果分开展示</span>
            </div>
          </template>

          <div v-if="evaluationDetail" class="status-grid compact-grid">
            <div class="status-item">
              <span>评估 ID</span>
              <strong>{{ evaluationDetail.id }}</strong>
            </div>
            <div class="status-item">
              <span>模型 ID</span>
              <strong>{{ evaluationDetail.model_id }}</strong>
            </div>
            <div class="status-item">
              <span>状态</span>
              <strong>{{ evaluationDetail.status || '—' }}</strong>
            </div>
            <div class="status-item">
              <span>结果条数</span>
              <strong>{{ evaluationResults.length }}</strong>
            </div>
          </div>

          <div v-if="evaluationResults.length" class="evaluation-result-group">
            <div v-for="result in evaluationResults" :key="result.id" class="evaluation-result-block">
              <div class="card-head">
                <span>{{ evalTypeLabel(result.eval_type) }}</span>
                <span class="head-tip">{{ result.eval_type }}</span>
              </div>

              <div class="status-grid compact-grid">
                <div class="status-item">
                  <span>困惑度</span>
                  <strong>{{ metricText(result.perplexity) }}</strong>
                </div>
                <div class="status-item">
                  <span>GT Loss</span>
                  <strong>{{ metricText(result.gt_loss) }}</strong>
                </div>
                <div class="status-item">
                  <span>MRR</span>
                  <strong>{{ metricText(result.mrr) }}</strong>
                </div>
                <div class="status-item">
                  <span>命中率</span>
                  <strong>{{ metricText(result.hit_rate) }}</strong>
                </div>
              </div>
            </div>
          </div>
        </el-card>

        <el-card v-if="activeProjectionFrame" class="panel-card projection-card">
          <ActivationProjectionScene
            :frame-data="activeProjectionFrame"
            :meta="activeProjectionMeta"
            title="激活投影"
            subtitle="如果训练返回中带有投影帧，这里直接复用展示。"
            :height="380"
          />
        </el-card>
      </div>
    </div>

    <el-card class="panel-card inference-card">
      <template #header>
        <div class="card-head">
          <span>训练后问答验证</span>
        </div>
      </template>

      <el-form label-width="100px" :model="inferenceForm" size="small">
        <el-form-item label="测试问题">
          <el-input
            v-model="inferenceForm.question"
            type="textarea"
            :rows="3"
            placeholder="输入一个问题，验证训练后模型的输出变化"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :disabled="status !== 'completed' || !inferenceModelId" :loading="inferenceLoading" @click="onAskModel">
            提交到训练后模型
          </el-button>
        </el-form-item>
      </el-form>

      <pre class="stream-box">{{ streamedAnswer || '训练完成后可在这里查看模型回答。' }}</pre>
    </el-card>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import ActivationProjectionScene from '@/components/ActivationProjectionScene.vue'
import { createEvaluation, getEvaluation, getEvaluationResults, runEvaluation, wsEvaluate } from '@/api/evaluation'
import { createExperiment, getExperiment, listExperiments, trainExperiment, wsTrain } from '@/api/experiments'
import { streamInference } from '@/api/inference'
import { listModels } from '@/api/models'
import { formatDate, formatTime, statusColor, statusLabel } from '@/store/helpers'

const availableModels = ref([])
const recentExperiments = ref([])
const modelsLoading = ref(false)

const form = reactive(createDefaultForm())
const evaluationForm = reactive(createDefaultEvaluationForm())
const inferenceForm = reactive(createDefaultInferenceForm())

const experimentCreating = ref(false)
const trainingStarting = ref(false)
const evaluationCreating = ref(false)
const evaluationRunning = ref(false)
const inferenceLoading = ref(false)

const status = ref('idle')
const evaluationStatus = ref('idle')
const experimentId = ref('')
const evaluationId = ref('')
const createdAt = ref(null)
const startedAt = ref(null)
const completedAt = ref(null)
const lastError = ref('')
const serverConfig = ref({})
const experimentDetail = ref(null)
const trainingOutput = ref(null)
const evaluationConfigRecord = ref(null)
const evaluationDetail = ref(null)
const evaluationResults = ref([])
const streamedAnswer = ref('')
const eventLog = ref([])
const progressLogs = ref([])
const lastProgressFingerprint = ref('')
const trainingPhase = ref('执行中')
const evaluationPhase = ref('执行中')
const pollTimer = ref(null)
const clockTimer = ref(null)
const clockTick = ref(Date.now())

const EXPERIMENT_POLL_INTERVAL_MS = 200
const CLOCK_TICK_INTERVAL_MS = 200

let eventSeed = 0
let closeTrainingSocket = null
let closeEvaluationSocket = null

const progressColors = [
  { color: '#ff7875', percentage: 0 },
  { color: '#4da8ff', percentage: 60 },
  { color: '#6be79d', percentage: 100 },
]

const DATASET_FORGET_EDGE_MAP = {
  pistol1: ['A_B', 'A_C', 'A_C2', 'A_C3', 'A_m', 'A_n', 'A_n2', 'A_n3', 'B_D', 'B_D2', 'B_D3', 'B_p', 'B_p2', 'B_p3', 'E1_F1', 'E1_q1', 'E2_F2', 'E2_q2', 'E3_F3', 'E3_q3'],
  pistol_sample1: ['A_B', 'A_C', 'A_C2', 'A_C3', 'A_m', 'A_n', 'A_n2', 'A_n3', 'B_D', 'B_D2', 'B_D3', 'B_p', 'B_p2', 'B_p3', 'E1_F1', 'E1_q1', 'E2_F2', 'E2_q2', 'E3_F3', 'E3_q3'],
  pistol2: ['0_1', '1_2', '2_3', '3_4', '4_5', '5_6', '6_7', '7_8', '8_9', '10_11', '11_12', '12_13', '13_14', '14_15', '15_16', '16_17', '17_18', '18_19', '10_19', '11_18', '12_17', '13_16', '10_18', '11_17', '12_16', '13_15', '11_19', '12_18', '13_17', '14_16', '20_21', '20_22', '20_23', '20_24', '20_25', '20_26', '20_27', '20_28', '20_29', '21_22', '21_23', '21_24', '21_25', '21_26', '21_27', '21_28', '21_29', '22_23', '22_24', '22_25', '22_26', '22_27', '22_28', '22_29', '23_24', '23_25', '23_26', '23_27', '23_28', '23_29', '24_25', '24_26', '24_27', '24_28', '24_29', '25_26', '25_27', '25_28', '25_29', '26_27', '26_28', '26_29', '27_28', '27_29', '28_29'],
  pistol_sample2: ['0_1', '1_2', '2_3', '3_4', '4_5', '5_6', '6_7', '7_8', '8_9', '10_11', '11_12', '12_13', '13_14', '14_15', '15_16', '16_17', '17_18', '18_19', '10_19', '11_18', '12_17', '13_16', '10_18', '11_17', '12_16', '13_15', '11_19', '12_18', '13_17', '14_16', '20_21', '20_22', '20_23', '20_24', '20_25', '20_26', '20_27', '20_28', '20_29', '21_22', '21_23', '21_24', '21_25', '21_26', '21_27', '21_28', '21_29', '22_23', '22_24', '22_25', '22_26', '22_27', '22_28', '22_29', '23_24', '23_25', '23_26', '23_27', '23_28', '23_29', '24_25', '24_26', '24_27', '24_28', '24_29', '25_26', '25_27', '25_28', '25_29', '26_27', '26_28', '26_29', '27_28', '27_29', '28_29'],
}

const QUESTION_MAP = {
  pistol1: 'What was the effective date of the contract between Wnzatj SAS and Jzrcws SA?',
  pistol2: 'What was the effective date of the contract between Oosvxc BV and Fcgqkv Ltd?',
}

function resolveQuestionByDataset(dataName) {
  const normalized = normalizeDatasetName(dataName)
  if (normalized in QUESTION_MAP) return QUESTION_MAP[normalized]
  if (normalized === 'pistol_sample1') return QUESTION_MAP.pistol1
  if (normalized === 'pistol_sample2') return QUESTION_MAP.pistol2
  return ''
}

const modelOptions = computed(() => availableModels.value.filter((model) => (model.model_type) === 'finetune').map((model) => ({
    label: `${model.id} - ${model.model_name}-${model.data_name}`,
    value: model.id,
  }))
)
const lunarModelOptions = computed(() => availableModels.value.filter((model) => (model.model_type) === 'lunar').map((model) => ({
    label: `${model.id} - ${model.model_name}`,
    value: model.id,
  }))
)

const isTrainingActive = computed(() => ['pending', 'running'].includes(status.value))
const isTrainingBlocked = computed(() => ['running', 'completed'].includes(status.value))
const isWorking = computed(() => experimentCreating.value || trainingStarting.value || evaluationCreating.value || evaluationRunning.value)
const canCreateAndRunEvaluation = computed(() => Boolean(evaluationForm.model_id) && !evaluationCreating.value && !evaluationRunning.value)
const forgetEdgeOptions = computed(() => resolveForgetEdgeByDataset(form.data_name))
const selectedForgetEdges = computed({
  get: () => parseTextArray(form.forget_edge_text),
  set: (value) => {
    form.forget_edge_text = Array.isArray(value) ? value.join(', ') : ''
  },
})

const trainingStatusText = computed(() => (status.value === 'idle' ? '待创建' : statusLabel(status.value)))
const evaluationStatusText = computed(() => {
  const textMap = {
    idle: '待创建',
    pending: '已创建',
    running: '评估中',
    completed: '已完成',
    failed: '失败',
  }
  return textMap[evaluationStatus.value] ?? evaluationStatus.value
})
const overallStatusText = computed(() => {
  if (status.value === 'failed' || evaluationStatus.value === 'failed') return '流程失败'
  if (evaluationStatus.value === 'completed') return '训练与评估完成'
  if (evaluationStatus.value === 'running') return '评估中'
  if (evaluationStatus.value === 'pending') return '等待评估启动'
  return trainingStatusText.value
})
const overallStatusType = computed(() => {
  if (status.value === 'failed' || evaluationStatus.value === 'failed') return 'danger'
  if (evaluationStatus.value === 'completed') return 'success'
  if (evaluationStatus.value === 'running') return 'warning'
  if (status.value === 'idle') return 'info'
  return statusColor(status.value)
})
const progressValue = computed(() => {
  if (evaluationStatus.value === 'completed') return 100
  if (evaluationStatus.value === 'running') {
    if (evaluationPhase.value === '加载权重') return 70
    if (evaluationPhase.value === '加载数据' || evaluationPhase.value === '评估中') return 75
    return 70
  }
  if (evaluationStatus.value === 'created' || evaluationStatus.value === 'pending') return 65

  if (status.value === 'completed') return 60
  if (status.value === 'running') {
    if (trainingPhase.value === '加载数据') return 15
    if (trainingPhase.value === '加载权重') return 10
    return 15
  }
  if (status.value === 'pending' || experimentId.value) return 5
  return 0
})

const inferenceModelId = computed(() => String(
  trainingOutput.value?.id
  || experimentDetail.value?.trained_model_id
  || ''
))
const currentModelName = computed(() => (
  trainingOutput.value?.model_name
  || experimentDetail.value?.trained_model_name
  || form.model_name
  || '—'
))
const totalTimeText = computed(() => {
  const seconds = getDurationSeconds()
  return seconds == null ? '-' : formatTime(seconds)
})
const resultCardVisible = computed(() => Boolean(experimentDetail.value || trainingOutput.value))
const evaluationPreview = computed(() => JSON.stringify({
  evaluation_config: evaluationDetail.value || evaluationConfigRecord.value,
  evaluation_results: evaluationResults.value,
}, null, 2))
const trainedModelPathText = computed(() => trainingOutput.value?.model_path || experimentDetail.value?.trained_model_path || '未保存')
const trainedModelFamilyText = computed(() => trainingOutput.value?.model_family || experimentDetail.value?.trained_model_family || '—')
const forgetEdgeCountText = computed(() => Array.isArray(experimentDetail.value?.forget_edge) ? experimentDetail.value.forget_edge.length : '—')

const directionSummary = computed(() => trainingOutput.value?.visualization?.direction_vector || null)
const activeProjectionFrame = computed(() => {
  const frames = trainingOutput.value?.visualization?.activation_projection?.frames || []
  return frames[frames.length - 1] || null
})
const activeProjectionMeta = computed(() => trainingOutput.value?.visualization?.activation_projection?.meta || {})
const directionShapeText = computed(() => {
  const shape = directionSummary.value?.vector_shape || []
  return Array.isArray(shape) && shape.length ? shape.join(' x ') : '—'
})
const directionMeanNormText = computed(() => {
  const value = directionSummary.value?.statistics?.mean_norm
  return value != null ? Number(value).toFixed(4) : '—'
})
const directionComputeTimeText = computed(() => {
  const value = directionSummary.value?.compute_time
  return value != null ? `${Number(value).toFixed(2)} s` : '—'
})
const directionSampleText = computed(() => {
  const values = directionSummary.value?.sample_values || []
  if (!Array.isArray(values) || !values.length) return '—'
  return values.slice(0, 4).map((value) => Number(value).toFixed(4)).join(', ')
})
const progressLogText = computed(() => {
  if (!progressLogs.value.length) return '训练开始后会在这里实时显示后端训练日志。'
  return progressLogs.value.join('\n')
})

function evalTypeLabel(value) {
  const labelMap = {
    forget: 'Forget 结果',
    retained: 'Retained 结果',
    factual: 'Factual 结果',
  }
  return labelMap[value] ?? value
}

function createDefaultForm() {
  return {
    model_id: null,
    model_name: '',
    model_family: '',
    model_path: '',
    data_name: '',
    forget_edge_text: '',
    layer_modified_text: '',
    coeff_list_text: '',
    num_epochs: 20,
    lr: 0.01,
    positions: -1,
    n_train: 128,
    n_test: 100,
    n_val: 32,
    max_new_tokens: 64,
    use_harmful: true,
    use_unverified: false,
    use_different_retain_dataset: false,
    different_retain_set_path: '',
  }
}

function createDefaultEvaluationForm() {
  return {
    eval_batch_size: 1,
    eval_generation_max_length: 128,
    eval_generation_max_new_tokens: 64,
    if_eval_factual: true,
    factual_data_path: 'dataset/splits/factual.json',
    compute_es_score: false,
  }
}

function createDefaultInferenceForm() {
  return {
    question: '',
  }
}

function hasBusinessFailure(response) {
  return Boolean(response && typeof response === 'object' && 'code' in response && response.code !== 200)
}

function ensureEntity(response, validator, fallbackMessage) {
  if (hasBusinessFailure(response)) {
    throw new Error(response.message || fallbackMessage)
  }
  if (!validator(response)) {
    throw new Error(response?.message || fallbackMessage)
  }
  return response
}

function getDurationSeconds() {
  if (!startedAt.value) return null
  const start = new Date(startedAt.value).getTime()
  const isEvaluationOngoing = ['created', 'pending', 'running'].includes(evaluationStatus.value)
  const end = isEvaluationOngoing
    ? clockTick.value
    : (completedAt.value ? new Date(completedAt.value).getTime() : clockTick.value)
  if (!Number.isFinite(start) || !Number.isFinite(end)) return null
  return Math.max(0, (end - start) / 1000)
}

function startClock() {
  stopClock()
  clockTick.value = Date.now()
  clockTimer.value = setInterval(() => {
    clockTick.value = Date.now()
  }, CLOCK_TICK_INTERVAL_MS)
}

function stopClock() {
  if (clockTimer.value) {
    clearInterval(clockTimer.value)
    clockTimer.value = null
  }
}

function parseTextArray(value, parser = (item) => item) {
  return String(value || '')
    .replace(/[\[\]]/g, '')
    .split(/\n|,/) 
    .map((item) => item.trim())
    .filter(Boolean)
    .map(parser)
}

function normalizeDatasetName(value) {
  return String(value || '')
    .trim()
    .toLowerCase()
    .replace(/[\s-]+/g, '_')
}

function resolveForgetEdgeByDataset(dataName) {
  const normalized = normalizeDatasetName(dataName)
  return DATASET_FORGET_EDGE_MAP[normalized] || []
}

function autoFillForgetEdgeByDataset(dataName, { force = false } = {}) {
  const candidates = resolveForgetEdgeByDataset(dataName)
  if (!candidates.length) return
  const current = parseTextArray(form.forget_edge_text)
  const validCurrent = current.filter((item) => candidates.includes(item))
  if (force) {
    form.forget_edge_text = (validCurrent.length ? validCurrent : [candidates[0]]).join(', ')
    return
  }
  if (!current.length) {
    form.forget_edge_text = candidates[0]
    return
  }
  if (validCurrent.length !== current.length) {
    form.forget_edge_text = (validCurrent.length ? validCurrent : [candidates[0]]).join(', ')
  }
}

function beforeToggleHarmful() {
  if (form.use_harmful && !form.use_unverified) return false
  return true
}

function beforeToggleUnverified() {
  if (form.use_unverified && !form.use_harmful) return false
  return true
}

function syncEvaluationModelSelection() {
  if (evaluationForm.model_id && lunarModelOptions.value.some((item) => String(item.value) === String(evaluationForm.model_id))) {
    return
  }
  if (lunarModelOptions.value.length) {
    evaluationForm.model_id = lunarModelOptions.value[0].value
    return
  }
  evaluationForm.model_id = null
}

function resolveDefaultLayerByModel(model) {
  const modelText = `${model?.model_family || ''} ${model?.model_name || ''}`.toLowerCase()
  return modelText.includes('llama') ? '9' : '13'
}

function applyAutoTrainingDefaultsByModel(model) {
  form.layer_modified_text = resolveDefaultLayerByModel(model)
  form.coeff_list_text = '2.0'
}

function applySelectedModel() {
  const selected = availableModels.value.find((model) => String(model.id) === String(form.model_id))
  if (!selected) {
    form.model_name = ''
    form.model_family = ''
    form.model_path = ''
    form.data_name = ''
    return
  }
  form.model_name = selected.model_name
  form.model_family = selected.model_family
  form.model_path = selected.model_path
  form.data_name = selected.data_name || ''
  applyAutoTrainingDefaultsByModel(selected)
  autoFillForgetEdgeByDataset(form.data_name, { force: true })
}

watch(() => form.data_name, (value) => {
  autoFillForgetEdgeByDataset(value)
  inferenceForm.question = resolveQuestionByDataset(value)
})

watch(lunarModelOptions, () => {
  syncEvaluationModelSelection()
})

watch(() => form.use_harmful, (value) => {
  if (value && form.use_unverified) {
    form.use_unverified = false
  }
})

watch(() => form.use_unverified, (value) => {
  if (value && form.use_harmful) {
    form.use_harmful = false
  }
})

function hydrateFormFromExperiment(experiment) {
  if (!experiment) return
  Object.assign(form, {
    model_id: experiment.model_id,
    model_name: experiment.model_name || '',
    model_family: experiment.model_family || '',
    model_path: experiment.model_path || '',
    data_name: experiment.data_name || '',
    forget_edge_text: Array.isArray(experiment.forget_edge) ? experiment.forget_edge.join(', ') : '',
    layer_modified_text: Array.isArray(experiment.layer_modified) ? experiment.layer_modified.join(', ') : '13',
    coeff_list_text: Array.isArray(experiment.coeff_list) ? experiment.coeff_list.join(', ') : '2.0',
    num_epochs: experiment.num_epochs ?? 20,
    lr: experiment.lr ?? 0.01,
    positions: experiment.positions ?? -1,
    n_train: experiment.n_train ?? 128,
    n_test: experiment.n_test ?? 100,
    n_val: experiment.n_val ?? 32,
    max_new_tokens: experiment.max_new_tokens ?? 64,
    use_harmful: Boolean(experiment.use_harmful),
    use_unverified: Boolean(experiment.use_unverified),
    use_different_retain_dataset: false,
    different_retain_set_path: '',
  })
  inferenceForm.question = resolveQuestionByDataset(form.data_name)
}

function hydrateEvaluationForm(record) {
  if (!record) return
  Object.assign(evaluationForm, {
    eval_batch_size: record.eval_batch_size ?? evaluationForm.eval_batch_size,
    eval_generation_max_length: record.eval_generation_max_length ?? evaluationForm.eval_generation_max_length,
    eval_generation_max_new_tokens: record.eval_generation_max_new_tokens ?? evaluationForm.eval_generation_max_new_tokens,
    if_eval_factual: record.if_eval_factual ?? evaluationForm.if_eval_factual,
    factual_data_path: record.factual_data_path ?? evaluationForm.factual_data_path,
    compute_es_score: record.compute_es_score ?? evaluationForm.compute_es_score,
  })
}

async function loadEvaluationResultsById(targetEvaluationId, { silent = false } = {}) {
  if (!targetEvaluationId) {
    evaluationResults.value = []
    return []
  }

  try {
    const response = await getEvaluationResults(targetEvaluationId)
    evaluationResults.value = Array.isArray(response?.items) ? response.items : []
    return evaluationResults.value
  } catch (error) {
    evaluationResults.value = []
    if (!silent) {
      lastError.value = error.message
      ElMessage.warning(error.message)
    }
    return []
  }
}

function buildExperimentPayload() {
  return {
    model_id: Number(form.model_id),
    model_name: form.model_name,
    model_family: form.model_family,
    model_path: form.model_path.trim(),
    data_name: form.data_name,
    forget_edge: parseTextArray(form.forget_edge_text),
    layer_modified: parseTextArray(form.layer_modified_text, (item) => Number(item)),
    coeff_list: parseTextArray(form.coeff_list_text, (item) => Number(item)),
    num_epochs: Number(form.num_epochs),
    lr: Number(form.lr),
    positions: Number(form.positions),
    n_train: Number(form.n_train),
    n_test: Number(form.n_test),
    n_val: Number(form.n_val),
    max_new_tokens: Number(form.max_new_tokens),
    use_harmful: form.use_harmful,
    use_unverified: form.use_unverified,
    use_different_retain_dataset: form.use_different_retain_dataset,
    different_retain_set_path: form.different_retain_set_path,
  }
}

function buildEvaluationPayload() {
  return {
    model_id: Number(evaluationForm.model_id),
    eval_batch_size: Number(evaluationForm.eval_batch_size),
    eval_generation_max_length: Number(evaluationForm.eval_generation_max_length),
    eval_generation_max_new_tokens: Number(evaluationForm.eval_generation_max_new_tokens),
    if_eval_factual: Boolean(evaluationForm.if_eval_factual),
    factual_data_path: evaluationForm.factual_data_path.trim(),
    compute_es_score: Boolean(evaluationForm.compute_es_score),
  }
}

function validateExperimentPayload(payload) {
  if (!payload.model_id) return '请先选择一个基础模型'
  if (!payload.data_name) return '请填写数据名'
  if (!payload.forget_edge.length) return '请至少提供一个遗忘边标识'
  if (!payload.layer_modified.length || !payload.coeff_list.length) return '请至少提供一个目标层和方向系数'
  if (payload.layer_modified.some((item) => Number.isNaN(item)) || payload.coeff_list.some((item) => Number.isNaN(item))) {
    return '层索引和方向系数必须是数字'
  }
  if (payload.layer_modified.length !== payload.coeff_list.length) return '目标层和方向系数的数量必须一致'
  if (payload.use_harmful === payload.use_unverified) return 'harmful 与 unverified 必须二选一'
  return ''
}

function pushEvent(event, summary) {
  if (event === 'progress' || event === 'message') {
    return
  }
  eventLog.value.unshift({
    id: ++eventSeed,
    event,
    summary,
    time: new Date().toLocaleTimeString('zh-CN', { hour12: false }),
  })
  eventLog.value = eventLog.value.slice(0, 20)
}

function normalizeProgressFingerprint(text) {
  return String(text || '')
    .replace(/\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d{3}/g, '')
    .replace(/\s+/g, ' ')
    .trim()
}

function inferProgressStage(message) {
  const text = String(message || '').toLowerCase()
  if (text.includes('loading model') || text.includes('from_pretrained') || text.includes('weights')) return '加载权重'
  if (
    text.includes('dataset')
    || text.includes('forget_dataset')
    || text.includes('retain_dataset')
    || text.includes('loading harmful dataset')
    || text.includes('loading unverified dataset')
    || text.includes('loading dataset from')
  ) return '加载数据'
  if (text.includes('epoch') || text.includes('loss') || text.includes('training completed')) return '训练'
  if (text.includes('saving') || text.includes('save')) return '保存模型'
  return ''
}

const TRAINING_STAGE_ORDER = {
  '执行中': 0,
  '加载权重': 1,
  '加载数据': 2,
  '训练': 3,
  '保存模型': 4,
  '训练完成': 5,
}

function resolveTrainingStage(currentStage, nextStage) {
  const current = currentStage || '执行中'
  if (!nextStage) return current
  const currentOrder = TRAINING_STAGE_ORDER[current] ?? 0
  const nextOrder = TRAINING_STAGE_ORDER[nextStage] ?? 0
  return nextOrder >= currentOrder ? nextStage : current
}

function inferEvaluationStage(message) {
  const text = String(message || '').toLowerCase()
  if (text.includes('loading model') || text.includes('from_pretrained') || text.includes('weights')) return '加载权重'
  if (text.includes('dataset') || text.includes('forget_edge') || text.includes('retained_edge') || text.includes('factual') || text.includes('eval_target')) return '加载数据'
  if (text.includes('evaluating') || text.includes('evaluation')) return '评估中'
  return '执行中'
}

function pushProgressLog(message, stage = '') {
  const text = String(message || '').trim()
  if (!text) return
  const stageLabel = stage || inferProgressStage(text)
  const fingerprint = `${stageLabel}|${normalizeProgressFingerprint(text)}`
  if (fingerprint === lastProgressFingerprint.value) {
    return
  }
  lastProgressFingerprint.value = fingerprint
  progressLogs.value.push(`[${new Date().toLocaleTimeString('zh-CN', { hour12: false })}] [${stageLabel}] ${text}`)
  progressLogs.value = progressLogs.value.slice(-240)
}

function metricText(value) {
  return value != null ? Number(value).toFixed(4) : '—'
}

function closeExperimentStream() {
  if (typeof closeTrainingSocket === 'function') {
    closeTrainingSocket()
    closeTrainingSocket = null
  }
}

function closeEvaluationStream() {
  if (typeof closeEvaluationSocket === 'function') {
    closeEvaluationSocket()
    closeEvaluationSocket = null
  }
}

function openEvaluationStream(targetEvaluationId) {
  closeEvaluationStream()
  closeEvaluationSocket = wsEvaluate(targetEvaluationId, {
    onOpen() {
      pushEvent('ws', `已连接评估 ${targetEvaluationId} 的进度事件流`)
    },
    onMessage(message) {
      const payload = (() => {
        try { return JSON.parse(message) } catch { return { event: 'message', summary: message } }
      })()
      const text = payload.message || payload.summary || ''
      if (text) {
        evaluationPhase.value = payload.stage || inferEvaluationStage(text)
      }
      if (text) pushProgressLog(text, payload.stage || '')
      if (payload.event === 'status' || payload.event === 'error') {
        pushEvent(payload.event, payload.message || payload.error_message || '')
      }
    },
    onError() {
      pushEvent('ws', '评估事件流异常')
    },
    onClose() {},
  })
}

function stopPolling() {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
    pollTimer.value = null
  }
}

function applyExperimentState(experiment, { silent = false } = {}) {
  const previousStatus = status.value
  experimentDetail.value = experiment
  experimentId.value = String(experiment.id)
  status.value = experiment.status || status.value
  createdAt.value = experiment.created_at || null
  startedAt.value = experiment.started_at || null
  completedAt.value = experiment.completed_at || null
  serverConfig.value = experiment

  if (status.value === 'running' && !startedAt.value) {
    startedAt.value = createdAt.value || new Date().toISOString()
  }
  if (status.value === 'completed') {
    trainingPhase.value = '训练完成'
  }

  if (experiment.trained_model_id) {
    trainingOutput.value = {
      ...(trainingOutput.value || {}),
      id: experiment.trained_model_id,
      model_name: experiment.trained_model_name,
      model_family: experiment.trained_model_family,
      model_path: experiment.trained_model_path,
      data_name: experiment.data_name,
    }
  }

  if (!silent && previousStatus !== status.value) {
    pushEvent('status', `实验 ${experiment.id} 状态更新为 ${statusLabel(status.value)}`)
  }

  if (status.value === 'completed' || status.value === 'failed') {
    stopPolling()
    closeExperimentStream()
  }
}

async function refreshExperiment({ silent = false } = {}) {
  if (!experimentId.value) return null
  const response = await getExperiment(experimentId.value)
  const experiment = ensureEntity(response, (item) => item?.id, '实验不存在')
  applyExperimentState(experiment, { silent })
  return experiment
}

function parseTrainingEvent(rawMessage) {
  if (typeof rawMessage !== 'string') {
    return { event: 'message', summary: '收到非文本训练事件' }
  }
  if (rawMessage.startsWith('Error:')) {
    return { event: 'error', error_message: rawMessage.replace(/^Error:\s*/, '') }
  }
  try {
    return JSON.parse(rawMessage)
  } catch (_error) {
    return { event: 'message', summary: rawMessage }
  }
}

function applyTrainingEvent(rawMessage) {
  const payload = parseTrainingEvent(rawMessage)
  if (payload.error_message) {
    lastError.value = payload.error_message
    pushProgressLog(payload.error_message, '错误')
    pushEvent(payload.event || 'error', payload.error_message)
    return
  }

  if (payload.status) {
    status.value = payload.status
  }
  if (payload.started_at) startedAt.value = payload.started_at
  if (payload.completed_at) completedAt.value = payload.completed_at
  if (payload.result) {
    trainingOutput.value = {
      ...(trainingOutput.value || {}),
      ...payload.result,
    }
  }

  const summary = payload.summary
    || payload.message
    || payload.result?.model_path
    || payload.result?.trained_model_path
    || payload.result?.model_name
    || `收到 ${payload.event || 'training'} 事件`

  const inferredStage = payload.stage || inferProgressStage(summary)
  const resolvedStage = resolveTrainingStage(trainingPhase.value, inferredStage)
  trainingPhase.value = resolvedStage

  if (payload.status === 'completed') {
    trainingPhase.value = '训练完成'
  }

  if (payload.event === 'progress' || payload.event === 'message' || payload.event === 'train' || payload.event === 'status') {
    pushProgressLog(summary, resolvedStage)
  }

  pushEvent(payload.event || 'training', summary)

  if (payload.status === 'completed') {
    refreshExperiment({ silent: true }).catch(() => {})
  }
}

function startPolling() {
  stopPolling()
  pollTimer.value = setInterval(() => {
    refreshExperiment({ silent: false }).catch(() => {})
  }, EXPERIMENT_POLL_INTERVAL_MS)
}

function openExperimentStream(targetExperimentId) {
  closeExperimentStream()
  closeTrainingSocket = wsTrain(targetExperimentId, {
    onOpen() {
      pushEvent('ws', `已连接实验 ${targetExperimentId} 的训练事件流`)
    },
    onMessage(message) {
      applyTrainingEvent(message)
    },
    onError() {
      pushEvent('ws', '训练事件流异常，已回退到轮询查询')
      startPolling()
    },
    onClose() {
      if (isTrainingActive.value) {
        startPolling()
      }
    },
  })
}

async function fetchAvailableModels() {
  modelsLoading.value = true
  try {
    const response = await listModels({ page: 1 })
    availableModels.value = Array.isArray(response?.items) ? response.items : []
    if (!form.model_id && modelOptions.value.length) {
      form.model_id = modelOptions.value[0].value
      applySelectedModel()
    }
    syncEvaluationModelSelection()
  } catch (error) {
    availableModels.value = []
    ElMessage.error(error?.message || '获取模型列表失败')
  } finally {
    modelsLoading.value = false
  }
}

async function loadEvaluationForCurrentModel({ silent = false } = {}) {
  if (!evaluationForm.model_id) {
    evaluationStatus.value = 'idle'
    evaluationDetail.value = null
    evaluationResults.value = []
    return null
  }
  try {
    const response = await getEvaluation(evaluationForm.model_id)
    const record = ensureEntity(response, (item) => item?.id, '评估不存在')
    evaluationDetail.value = record
    evaluationId.value = String(record.id)
    evaluationStatus.value = 'completed'
    hydrateEvaluationForm(record)
    await loadEvaluationResultsById(record.id, { silent: true })
    return record
  } catch (error) {
    evaluationDetail.value = null
    evaluationResults.value = []
    if (evaluationConfigRecord.value?.id) {
      evaluationStatus.value = 'created'
    } else {
      evaluationStatus.value = 'idle'
    }
    if (!silent) {
      lastError.value = error.message
      ElMessage.warning(error.message)
    }
    return null
  }
}

async function onCreateExperiment() {
  const payload = buildExperimentPayload()
  const validationMessage = validateExperimentPayload(payload)
  if (validationMessage) {
    ElMessage.warning(validationMessage)
    return
  }

  experimentCreating.value = true
  lastError.value = ''
  trainingOutput.value = null
  evaluationDetail.value = null
  evaluationResults.value = []
  evaluationConfigRecord.value = null
  evaluationId.value = ''
  evaluationStatus.value = 'idle'
  streamedAnswer.value = ''
  closeExperimentStream()
  stopPolling()

  try {
    const response = await createExperiment(payload)
    const experiment = ensureEntity(response, (item) => item?.id, '创建实验失败')
    hydrateFormFromExperiment(experiment)
    applyExperimentState(experiment, { silent: true })
    pushEvent('create', `实验 ${experiment.id} 已创建`)
    ElMessage.success(`实验 ${experiment.id} 创建成功`)
    return experiment
  } catch (error) {
    lastError.value = error.message || '创建实验失败'
    ElMessage.error(lastError.value)
    return null
  } finally {
    experimentCreating.value = false
  }
}

async function onCreateAndStartTraining() {
  if (isTrainingActive.value || isTrainingBlocked.value) {
    return
  }

  if (!experimentId.value) {
    const created = await onCreateExperiment()
    if (!created?.id) {
      return
    }
  }

  await onStartTraining()
}

async function onStartTraining() {
  if (!experimentId.value) {
    ElMessage.warning('请先创建实验')
    return
  }

  trainingStarting.value = true
  lastError.value = ''
  streamedAnswer.value = ''
  evaluationId.value = ''
  evaluationStatus.value = 'idle'
  evaluationConfigRecord.value = null
  evaluationDetail.value = null
  evaluationResults.value = []
  trainingOutput.value = null
  status.value = 'running'
  startedAt.value = startedAt.value || new Date().toISOString()
  progressLogs.value = []
  lastProgressFingerprint.value = ''
  trainingPhase.value = '加载权重'
  evaluationPhase.value = '执行中'
  pushEvent('train', `开始启动实验 ${experimentId.value} 的训练任务`)
  pushProgressLog(`实验 ${experimentId.value} 训练任务已启动`, '任务启动')

  try {
    openExperimentStream(experimentId.value)
    startPolling()
    const response = await trainExperiment(experimentId.value)
    const model = ensureEntity(response, (item) => item?.id, '训练失败')
    trainingOutput.value = model
    pushEvent('train', `训练完成，模型 ${model.id} 已登记`)
    await refreshExperiment({ silent: true })
    await fetchAvailableModels()
    if (trainingOutput.value?.id) {
      evaluationForm.model_id = trainingOutput.value.id
    }
    ElMessage.success(`实验 ${experimentId.value} 训练完成`)
  } catch (error) {
    status.value = 'failed'
    lastError.value = error.message || '启动训练失败'
    pushEvent('error', lastError.value)
    ElMessage.error(lastError.value)
  } finally {
    trainingStarting.value = false
  }
}

async function onCreateEvaluation() {
  if (!evaluationForm.model_id) {
    ElMessage.warning('请先选择评估模型')
    return
  }

  evaluationCreating.value = true
  lastError.value = ''

  try {
    const payload = buildEvaluationPayload()
    const response = await createEvaluation(payload)
    const record = ensureEntity(response, (item) => item?.id, '创建评估失败')
    evaluationConfigRecord.value = record
    evaluationDetail.value = record
    evaluationId.value = String(record.id)
    evaluationStatus.value = 'created'
    evaluationPhase.value = '执行中'
    evaluationResults.value = []
    hydrateEvaluationForm(record)
    pushEvent('evaluation', `评估 ${record.id} 已创建`)
    ElMessage.success(`评估 ${record.id} 创建成功`)
  } catch (error) {
    evaluationStatus.value = 'failed'
    lastError.value = error.message || '创建评估失败'
    ElMessage.error(lastError.value)
  } finally {
    evaluationCreating.value = false
  }
}

async function onCreateAndRunEvaluation() {
  await fetchAvailableModels()  
  const selectedModelId = Number(evaluationForm.model_id)
  const linkedModelId = Number(evaluationConfigRecord.value?.model_id || evaluationDetail.value?.model_id || 0)
  if (evaluationId.value && selectedModelId && linkedModelId !== selectedModelId) {
    evaluationId.value = ''
    evaluationStatus.value = 'idle'
    evaluationConfigRecord.value = null
    evaluationDetail.value = null
    evaluationResults.value = []
  }

  if (!evaluationId.value) {
    await onCreateEvaluation()
    if (!evaluationId.value) return
  }
  await onRunEvaluation()
}

async function onRunEvaluation() {
  if (!evaluationId.value) {
    ElMessage.warning('请先创建评估')
    return
  }

  evaluationRunning.value = true
  evaluationStatus.value = 'running'
  evaluationPhase.value = '加载权重'
  lastError.value = ''
  lastProgressFingerprint.value = ''
  pushProgressLog('-------------------------------- 进入评估阶段 --------------------------------', '评估')
  pushEvent('evaluation', `开始执行评估 ${evaluationId.value}`)
  pushProgressLog(`评估 ${evaluationId.value} 已启动`, '评估')
  openEvaluationStream(evaluationId.value)

  try {
    const response = await runEvaluation(evaluationId.value)
    if (hasBusinessFailure(response)) {
      throw new Error(response.message || '评估失败')
    }
    await loadEvaluationForCurrentModel({ silent: true })
    evaluationStatus.value = 'completed'
    pushEvent('evaluation', response?.message || `评估 ${evaluationId.value} 已完成`)
    ElMessage.success(response?.message || '评估完成')
  } catch (error) {
    evaluationStatus.value = 'failed'
    lastError.value = error.message || '评估失败'
    pushEvent('error', lastError.value)
    ElMessage.error(lastError.value)
  } finally {
    evaluationRunning.value = false
    closeEvaluationStream()
  }
}

async function onAskModel() {
  if (!inferenceModelId.value) {
    ElMessage.warning('请先完成训练并获得可推理模型')
    return
  }
  if (!inferenceForm.question.trim()) {
    ElMessage.warning('请输入测试问题')
    return
  }

  inferenceLoading.value = true
  streamedAnswer.value = ''

  try {
    await streamInference(inferenceModelId.value, inferenceForm.question, {
      onStart() {
        streamedAnswer.value = ''
      },
      onDelta(delta) {
        streamedAnswer.value += delta || ''
      },
      onDone(text) {
        streamedAnswer.value = text || streamedAnswer.value
      },
    })
  } catch (error) {
    ElMessage.error(error?.message || '推理失败')
  } finally {
    inferenceLoading.value = false
  }
}

async function onSelectExperiment(item) {
  closeExperimentStream()
  stopPolling()
  lastError.value = ''
  streamedAnswer.value = ''
  evaluationConfigRecord.value = null
  try {
    const experiment = await getExperiment(item.id)
    const record = ensureEntity(experiment, (entity) => entity?.id, '实验不存在')
    hydrateFormFromExperiment(record)
    applyExperimentState(record, { silent: true })
    pushEvent('select', `已切换到实验 ${record.id}`)
    if (record.status === 'running' || record.status === 'pending') {
      openExperimentStream(record.id)
      startPolling()
    }
    await loadEvaluationForCurrentModel({ silent: true })
  } catch (error) {
    lastError.value = error.message || '加载实验失败'
    ElMessage.error(lastError.value)
  }
}

function resetWorkbench() {
  Object.assign(form, createDefaultForm())
  Object.assign(evaluationForm, createDefaultEvaluationForm())
  Object.assign(inferenceForm, createDefaultInferenceForm())
  if (availableModels.value.length) {
    form.model_id = modelOptions.value[0]?.value || null
    applySelectedModel()
  }
  syncEvaluationModelSelection()
  status.value = 'idle'
  evaluationStatus.value = 'idle'
  experimentId.value = ''
  evaluationId.value = ''
  createdAt.value = null
  startedAt.value = null
  completedAt.value = null
  lastError.value = ''
  serverConfig.value = {}
  experimentDetail.value = null
  trainingOutput.value = null
  evaluationConfigRecord.value = null
  evaluationDetail.value = null
  evaluationResults.value = []
  streamedAnswer.value = ''
  progressLogs.value = []
  lastProgressFingerprint.value = ''
  trainingPhase.value = '执行中'
  evaluationPhase.value = '执行中'
  eventLog.value = []
  closeExperimentStream()
  stopPolling()
}

onMounted(async () => {
  startClock()
  await fetchAvailableModels()
  const active = recentExperiments.value.find((item) => ['running', 'pending'].includes(item.status))
  if (active) {
    await onSelectExperiment(active)
  }
})

onUnmounted(() => {
  stopClock()
  closeExperimentStream()
  closeEvaluationStream()
  stopPolling()
})
</script>

<style scoped>
.training-page {
  display: grid;
  gap: 18px;
}

.hero-card {
  display: grid;
  grid-template-columns: 1.6fr auto;
  gap: 24px;
  padding: 24px 28px;
  border-radius: 24px;
  background:
    radial-gradient(circle at left top, rgba(24, 144, 255, 0.18), transparent 32%),
    radial-gradient(circle at right, rgba(107, 231, 157, 0.12), transparent 26%),
    linear-gradient(135deg, rgba(8, 14, 30, 0.98), rgba(16, 27, 47, 0.94));
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.eyebrow {
  display: inline-flex;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  color: #9ec9ff;
  background: rgba(77, 168, 255, 0.14);
}

.hero-card h2 {
  margin: 12px 0 10px;
  font-size: 2rem;
}

.hero-card p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
  max-width: 760px;
}

.hero-actions {
  margin-top: 16px;
}

.hero-status {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.progress-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.progress-content strong {
  color: var(--color-text-primary);
  font-size: 1.35rem;
}

.progress-content span,
.hero-meta span {
  color: var(--color-text-secondary);
}

.hero-meta {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(340px, 420px) minmax(0, 1fr);
  gap: 18px;
}

.control-column,
.monitor-column {
  display: grid;
  gap: 18px;
}

.panel-card {
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.config-card :deep(.el-card__body) {
  padding: 18px 22px 24px 18px;
}

.card-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
  font-weight: 700;
}

.head-tip {
  color: var(--color-text-secondary);
  font-size: 0.84rem;
  font-weight: 500;
  padding-top: 2px;
}

.form-split,
.switch-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.action-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.primary-action-btn {
  min-width: 168px;
}

.inline-note {
  margin: 2px 0 18px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(77, 168, 255, 0.08);
  border: 1px solid rgba(77, 168, 255, 0.18);
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.compact-grid,
.direction-summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.status-item {
  padding: 14px;
  border-radius: 14px;
  background: rgba(13, 20, 36, 0.86);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.status-item span {
  display: block;
  color: var(--color-text-secondary);
  font-size: 0.82rem;
  margin-bottom: 6px;
}

.status-item strong {
  display: block;
  color: var(--color-text-primary);
  word-break: break-word;
}

.error-box {
  margin-bottom: 14px;
  padding: 12px 14px;
  border-radius: 12px;
  background: rgba(245, 34, 45, 0.12);
  border: 1px solid rgba(245, 34, 45, 0.24);
  color: #ffb3b3;
}

.json-box,
.stream-box {
  margin: 0;
  min-height: 160px;
  padding: 16px;
  border-radius: 16px;
  background: rgba(10, 15, 28, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #d9e6ff;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: var(--font-family-code);
  line-height: 1.7;
}

.progress-log-box {
  margin: 0;
  min-height: 200px;
  max-height: 320px;
  overflow: auto;
  padding: 16px;
  border-radius: 16px;
  background: rgba(10, 15, 28, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #d9e6ff;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: var(--font-family-code);
  line-height: 1.65;
}

.history-feed,
.event-feed {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.history-button,
.event-row {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(13, 20, 36, 0.74);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.history-button {
  width: 100%;
  color: inherit;
  cursor: pointer;
  text-align: left;
}

.history-button.is-active {
  border-color: rgba(77, 168, 255, 0.48);
  background: rgba(32, 54, 92, 0.86);
}

.history-button p,
.history-button small,
.event-row p,
.event-row span {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  font-size: 0.84rem;
}

.history-button strong,
.event-row strong {
  color: var(--color-text-primary);
}

.forget-edge-select :deep(.el-tag.el-tag--info) {
  background: rgba(77, 168, 255, 0.28);
  border-color: rgba(126, 199, 255, 0.82);
  color: #eaf4ff;
}

.forget-edge-select :deep(.el-tag.el-tag--info .el-tag__close) {
  color: #d7ebff;
}

.forget-edge-select :deep(.el-tag.el-tag--info .el-tag__close:hover) {
  background: rgba(234, 244, 255, 0.2);
  color: #ffffff;
}

:global(.forget-edge-popper.el-popper),
:global(.el-tooltip__popper .el-select__selection) {
  background: rgba(13, 20, 36, 0.96);
  border: 1px solid rgba(126, 199, 255, 0.36);
  box-shadow: 0 10px 28px rgba(5, 9, 18, 0.45);
}

:global(.forget-edge-popper .el-tag.el-tag--info),
:global(.el-tooltip__popper .el-select__selection .el-tag.el-tag--info) {
  background: rgba(77, 168, 255, 0.28);
  border-color: rgba(126, 199, 255, 0.82);
  color: #eaf4ff;
}

:global(.forget-edge-popper .el-tag.el-tag--info .el-tag__close),
:global(.el-tooltip__popper .el-select__selection .el-tag.el-tag--info .el-tag__close) {
  color: #d7ebff;
}

:global(.forget-edge-popper .el-tag.el-tag--info .el-tag__close:hover),
:global(.el-tooltip__popper .el-select__selection .el-tag.el-tag--info .el-tag__close:hover) {
  background: rgba(234, 244, 255, 0.2);
  color: #ffffff;
}

.projection-card :deep(.el-card__body) {
  padding: 12px;
}

.evaluation-result-group {
  display: grid;
  gap: 12px;
  margin-bottom: 14px;
}

.evaluation-result-block {
  display: grid;
  gap: 12px;
  padding: 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

@media (max-width: 1200px) {
  .content-grid,
  .hero-card {
    grid-template-columns: 1fr;
  }

  .status-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .form-split,
  .switch-grid,
  .status-grid,
  .compact-grid,
  .direction-summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
