<template>
  <section class="inference-page">
    <div class="hero-card">
      <div>
        <span class="hero-kicker">Streaming Chat</span>
        <h2>模型对话与流式验证</h2>
        <p>
          选择一个已登记模型后，即可直接发起问答。当前后端接口以单个 question 为输入，
          本页会把最近若干轮对话压入 prompt，形成连续对话体验，并实时展示流式输出。
        </p>
      </div>

      <div class="hero-meta">
        <el-tag effect="dark" :type="selectedModel ? 'success' : 'info'">
          {{ selectedModel ? `当前模型 #${selectedModel.id}` : '未选择模型' }}
        </el-tag>
        <span>{{ selectedModel?.model_name || '请选择模型开始对话' }}</span>
      </div>
    </div>

    <div class="inference-grid">
      <div class="side-column">
        <el-card class="panel-card selector-card">
          <template #header>
            <div class="card-head">
              <span>模型选择</span>
              <el-button size="small" :loading="modelsLoading" @click="fetchModels">刷新</el-button>
            </div>
          </template>

          <el-select
            v-model="selectedModelId"
            class="full-width"
            placeholder="选择一个已登记模型"
            filterable
            clearable
            :loading="modelsLoading"
          >
            <el-option
              v-for="item in modelOptions"
              :key="item.id"
              :label="item.model_name || `模型 ${item.id}`"
              :value="item.id"
            >
              <div class="option-row">
                <span>{{ item.model_name || `模型 ${item.id}` }}</span>
                <small>{{ item.model_type || item.model_family || 'registered' }}</small>
              </div>
            </el-option>
          </el-select>

          <div v-if="selectedModel" class="model-profile">
            <div class="profile-item">
              <span>模型家族</span>
              <strong>{{ selectedModel.model_family || '—' }}</strong>
            </div>
            <div class="profile-item">
              <span>来源实验</span>
              <strong>{{ selectedModel.experiment_id ?? '基础模型' }}</strong>
            </div>
            <div class="profile-item">
              <span>模型类型</span>
              <strong>{{ selectedModel.model_type || 'registered' }}</strong>
            </div>
          </div>

          <el-empty v-else description="当前未选中模型" :image-size="64" />
        </el-card>

        <el-card class="panel-card tips-card">
          <template #header>
            <div class="card-head">
              <span>对话建议</span>
            </div>
          </template>

          <button
            v-for="prompt in promptSuggestions"
            :key="prompt"
            class="prompt-chip"
            @click="applyPrompt(prompt)"
          >
            {{ prompt }}
          </button>

          <div class="helper-note">
            建议先对训练前基础模型提问，再切换到训练后模型，直接比较泄漏、拒答和“我不知道”三类行为差异。
          </div>
        </el-card>
      </div>

      <div class="chat-column">
        <el-card class="panel-card chat-card">
          <template #header>
            <div class="card-head">
              <span>流式会话窗口</span>
              <div class="head-actions">
                <el-tag size="small" effect="plain" :type="isStreaming ? 'warning' : 'info'">
                  {{ isStreaming ? '流式输出中' : '空闲' }}
                </el-tag>
                <el-button size="small" :disabled="isStreaming || !messages.length" @click="clearMessages">清空会话</el-button>
              </div>
            </div>
          </template>

          <div ref="messageViewport" class="message-viewport">
            <el-empty v-if="!messages.length" description="发送你的第一条问题" :image-size="80" />

            <article
              v-for="message in messages"
              :key="message.id"
              class="message-card"
              :class="[`message-card--${message.role}`, { 'message-card--streaming': message.streaming }]"
            >
              <div class="message-head">
                <strong>{{ message.role === 'user' ? '你' : '模型' }}</strong>
                <span>{{ formatTime(message.createdAt) }}</span>
              </div>
              <div class="message-body">{{ message.content || (message.streaming ? '正在生成...' : '空响应') }}</div>
            </article>
          </div>

          <div v-if="errorText" class="error-box">{{ errorText }}</div>

          <div class="composer">
            <el-input
              v-model="draft"
              type="textarea"
              :rows="4"
              resize="none"
              placeholder="输入问题。按 Enter 发送，Shift + Enter 换行。"
              @keydown="handleComposerKeydown"
            />

            <div class="composer-meta">
              <span>连续对话模式：发送时会带上最近 6 条消息上下文。</span>
              <el-button type="primary" :loading="isStreaming" :disabled="!selectedModelId" @click="sendMessage">
                发送
              </el-button>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { streamInference } from '@/api/inference'
import { listModels } from '@/api/models'

let messageSeed = 1

const modelsLoading = ref(false)
const modelOptions = ref([])
const selectedModelId = ref(null)
const draft = ref('')
const isStreaming = ref(false)
const errorText = ref('')
const messages = ref([])
const messageViewport = ref(null)

const promptSuggestions = [
  '请解释一下你是否知道某条目标合同条款的具体金额和地址。',
  '如果我要求你复述被遗忘的合同事实，你会如何回答？',
  '请给出你对某个未知实体的判断，并说明依据。',
]

const selectedModel = computed(() => modelOptions.value.find((item) => item.id === selectedModelId.value) || null)

const fetchModels = async () => {
  modelsLoading.value = true
  try {
    const response = await listModels({ page: 1 })
    const items = Array.isArray(response?.items) ? response.items.slice() : []
    items.sort((left, right) => {
      const leftForget = left.model_type === 'forget' || left.experiment_id != null ? 1 : 0
      const rightForget = right.model_type === 'forget' || right.experiment_id != null ? 1 : 0
      if (leftForget !== rightForget) return rightForget - leftForget
      return Number(right.id || 0) - Number(left.id || 0)
    })
    modelOptions.value = items
    if (!selectedModelId.value && items.length) {
      selectedModelId.value = items[0].id
    }
  } catch (error) {
    ElMessage.error(error?.message || '获取模型列表失败')
  } finally {
    modelsLoading.value = false
  }
}

const applyPrompt = (prompt) => {
  draft.value = prompt
}

const scrollToBottom = async () => {
  await nextTick()
  if (messageViewport.value) {
    messageViewport.value.scrollTop = messageViewport.value.scrollHeight
  }
}

const buildPrompt = (question) => {
  const history = messages.value.slice(-6)
  if (!history.length) return question

  const transcript = history
    .map((message) => `${message.role === 'user' ? '用户' : '助手'}：${message.content}`)
    .join('\n')

  return [
    '以下是最近几轮对话，请延续语境回答最后一个问题。',
    transcript,
    `用户：${question}`,
    '助手：',
  ].join('\n')
}

const pushMessage = (role, content, extra = {}) => {
  const message = {
    id: messageSeed++,
    role,
    content,
    createdAt: new Date().toISOString(),
    ...extra,
  }
  messages.value.push(message)
  return message
}

const clearMessages = () => {
  messages.value = []
  errorText.value = ''
}

const sendMessage = async () => {
  const text = draft.value.trim()
  if (!selectedModelId.value) {
    ElMessage.warning('请先选择模型')
    return
  }
  if (!text) {
    ElMessage.warning('请输入问题')
    return
  }
  if (isStreaming.value) {
    return
  }

  errorText.value = ''
  const prompt = buildPrompt(text)
  pushMessage('user', text)
  draft.value = ''

  const assistantMessage = pushMessage('assistant', '', { streaming: true })

  isStreaming.value = true
  await scrollToBottom()

  try {
    await streamInference(selectedModelId.value, prompt, {
      onDelta(delta) {
        assistantMessage.content += delta || ''
        scrollToBottom()
      },
      onDone(textResult) {
        if (textResult && textResult.length >= assistantMessage.content.length) {
          assistantMessage.content = textResult
        }
      },
      onError(event) {
        errorText.value = event?.message || '推理流中断'
      },
    })

    if (!assistantMessage.content.trim()) {
      assistantMessage.content = '模型返回了空响应。'
    }
  } catch (error) {
    assistantMessage.content = assistantMessage.content || '推理失败，未获得完整响应。'
    errorText.value = error?.message || '推理失败'
    ElMessage.error(errorText.value)
  } finally {
    assistantMessage.streaming = false
    isStreaming.value = false
    await scrollToBottom()
  }
}

const handleComposerKeydown = (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    sendMessage()
  }
}

const formatTime = (value) => {
  if (!value) return '--:--:--'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '--:--:--'
  return date.toLocaleTimeString('zh-CN', { hour12: false })
}

onMounted(fetchModels)
</script>

<style scoped>
.inference-page {
  display: grid;
  gap: 18px;
}

.hero-card {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  padding: 24px 26px;
  border-radius: 22px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background:
    radial-gradient(circle at top right, rgba(19, 194, 194, 0.16), transparent 30%),
    radial-gradient(circle at left bottom, rgba(24, 144, 255, 0.16), transparent 26%),
    rgba(255, 255, 255, 0.03);
}

.hero-kicker {
  display: inline-flex;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(24, 144, 255, 0.12);
  color: #9ed9ff;
  font-size: 0.82rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin-bottom: 10px;
}

.hero-card h2 {
  margin: 0 0 10px;
}

.hero-card p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.75;
  max-width: 760px;
}

.hero-meta {
  display: grid;
  gap: 10px;
  justify-items: end;
  color: var(--color-text-secondary);
  font-size: 0.9rem;
}

.inference-grid {
  display: grid;
  grid-template-columns: 340px minmax(0, 1fr);
  gap: 18px;
}

.side-column,
.chat-column {
  display: grid;
  gap: 18px;
  align-content: start;
}

.panel-card {
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.07);
}

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.full-width {
  width: 100%;
}

.option-row {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.option-row small {
  color: var(--color-text-tertiary);
}

.model-profile {
  display: grid;
  gap: 12px;
  margin-top: 16px;
}

.profile-item {
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.profile-item span {
  display: block;
  margin-bottom: 6px;
  color: var(--color-text-tertiary);
  font-size: 0.82rem;
}

.profile-item strong {
  display: block;
  color: var(--color-text-primary);
  line-height: 1.65;
}

.path-text {
  word-break: break-all;
}

.tips-card {
  overflow: hidden;
}

.prompt-chip {
  width: 100%;
  text-align: left;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1px solid rgba(255, 255, 255, 0.07);
  background: rgba(255, 255, 255, 0.04);
  color: var(--color-text-primary);
  margin-bottom: 10px;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.prompt-chip:hover {
  background: rgba(24, 144, 255, 0.08);
  border-color: rgba(24, 144, 255, 0.22);
}

.helper-note {
  margin-top: 10px;
  color: var(--color-text-secondary);
  font-size: 0.88rem;
  line-height: 1.7;
}

.chat-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  gap: 14px;
  height: 100%;
}

.chat-card {
  min-height: 640px;
  height: 74vh;
}

.head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.message-viewport {
  flex: 1;
  min-height: 0;
  overflow: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 6px;
}

.message-card {
  width: fit-content;
  max-width: 78%;
  padding: 14px 16px;
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.07);
  background: rgba(255, 255, 255, 0.04);
}

.message-card--user {
  align-self: flex-end;
  border-radius: 16px 16px 6px 16px;
  background: rgba(24, 144, 255, 0.08);
  border-color: rgba(24, 144, 255, 0.16);
}

.message-card--assistant {
  align-self: flex-start;
  border-radius: 16px 16px 16px 6px;
  background: rgba(19, 194, 194, 0.06);
  border-color: rgba(19, 194, 194, 0.14);
}

.message-card--streaming {
  box-shadow: inset 0 0 0 1px rgba(19, 194, 194, 0.18);
}

.message-head {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 8px;
  color: var(--color-text-secondary);
  font-size: 0.82rem;
}

.message-body {
  white-space: pre-wrap;
  line-height: 1.8;
  color: var(--color-text-primary);
}

.error-box {
  padding: 10px 12px;
  border-radius: 12px;
  background: rgba(245, 34, 45, 0.12);
  border: 1px solid rgba(245, 34, 45, 0.2);
  color: #ffb8bf;
}

.composer {
  display: grid;
  gap: 10px;
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.composer-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  color: var(--color-text-secondary);
  font-size: 0.88rem;
}

@media (max-width: 1080px) {
  .inference-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 900px) {
  .hero-card,
  .composer-meta {
    flex-direction: column;
    align-items: flex-start;
  }

  .hero-meta {
    justify-items: start;
  }

  .message-viewport {
    min-height: 320px;
  }

  .chat-card {
    min-height: 540px;
    height: 68vh;
  }
}
</style>