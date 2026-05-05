<template>
  <section class="models-page">
    <div class="toolbar">
      <span class="toolbar-note">当前页面仅保留两类信息：固定基座模型与训练产物模型（LUNAR）。</span>
      <el-button size="small" @click="fetchModels" :loading="loading">刷新训练产物</el-button>
    </div>

    <el-card class="panel-card intro-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>基线模型</h3>
            <p>以下四个模型是当前工作台固定采用的基座模型。这里不只展示名字，而是说明它们在 LUNAR 复现实验中的定位、优势和适用场景。</p>
          </div>
        </div>
      </template>

      <div class="model-overview-grid">
        <article v-for="model in supportedModels" :key="model.name" class="model-overview-card">
          <div class="model-overview-head">
            <div>
              <h4>{{ model.name }}</h4>
              <span class="model-overview-role">{{ model.useCase }}</span>
            </div>
            <el-tag size="small" effect="dark">{{ model.model_size }}</el-tag>
          </div>
          <div class="model-overview-meta">{{ model.modelId }}</div>
          <p>{{ model.description }}</p>

          <div class="model-overview-kv">
            <div class="overview-kv-item">
              <span>架构</span>
              <strong>{{ model.architecture }}</strong>
            </div>
            <div class="overview-kv-item">
              <span>实验定位</span>
              <strong>{{ model.useCase }}</strong>
            </div>
          </div>

          <div class="model-overview-block">
            <h5>为什么选它</h5>
            <p>{{ model.strengths }}</p>
          </div>

          <div class="model-overview-block">
            <h5>在 LUNAR 里的角色</h5>
            <p>{{ model.fitForLunar }}</p>
          </div>

          <div class="model-overview-tags">
            <span v-for="point in model.highlights" :key="point">{{ point }}</span>
          </div>
        </article>
      </div>
    </el-card>

    <el-card class="panel-card forget-card">
      <template #header>
        <div class="card-header-block">
          <div>
            <h3>训练产物模型（LUNAR）</h3>
            <p>这里仅展示训练完成后登记的 LUNAR 模型，用于评估与推理验证。</p>
          </div>
        </div>
      </template>

      <el-empty v-if="!lunarModels.length" description="当前还没有训练产物模型" :image-size="68" />
      <el-table v-else :data="lunarModels" stripe style="width:100%">
        <el-table-column prop="id" label="模型 ID" width="100" />
        <el-table-column prop="model_name" label="模型名称" min-width="180" />
        <el-table-column prop="model_family" label="模型家族" min-width="140" />
        <el-table-column prop="data_name" label="数据集" min-width="130" />
        <el-table-column prop="model_type" label="类型" width="110" />
      </el-table>
    </el-card>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { listModels } from '@/api/models'
import { MODEL_PRESETS } from '@/store/models'

const supportedModels = MODEL_PRESETS

const models       = ref([])
const loading      = ref(false)
const lunarModels  = computed(() => models.value
  .filter((model) => model.model_type === 'lunar')
  .sort((left, right) => Number(right.id || 0) - Number(left.id || 0)))

const fetchModels = async () => {
  loading.value = true
  try {
    const response = await listModels({ page: 1, page_size: 200 })
    models.value = response.items ?? []
  } catch (err) {
    ElMessage.error(err?.message || '获取模型列表失败')
  } finally {
    loading.value = false
  }
}

onMounted(fetchModels)
</script>

<style scoped>
.toolbar { 
  display: flex; 
  justify-content: space-between; 
  align-items: center; 
  gap: 12px; 
  margin-bottom: 12px; 
}
.toolbar-note { color: var(--color-text-secondary); font-size: 0.9rem; }
.panel-card { border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); overflow: hidden; }
.intro-card { margin-bottom: 16px; }
.forget-card { margin-bottom: 16px; }
.card-header-block h3 { margin: 0 0 6px; font-size: 1.02rem; }
.card-header-block p { margin: 0; color: var(--color-text-secondary); font-size: 0.88rem; line-height: 1.6; }
.model-overview-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.model-overview-card {
  padding: 18px;
  border-radius: 14px;
  background:
    radial-gradient(circle at top right, rgba(24,144,255,0.10), transparent 28%),
    rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  display: grid;
  gap: 12px;
}
.model-overview-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 8px; }
.model-overview-head h4 { margin: 0; font-size: 0.98rem; }
.model-overview-role { display: inline-block; margin-top: 4px; font-size: 0.8rem; color: var(--color-lunar-cyan); }
.model-overview-meta { font-family: var(--font-family-code); font-size: 0.78rem; color: var(--color-lunar-cyan); margin-bottom: 10px; word-break: break-all; }
.model-overview-card p { margin: 0 0 12px; color: var(--color-text-secondary); font-size: 0.88rem; line-height: 1.65; }
.model-overview-kv { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.overview-kv-item { padding: 10px 12px; border-radius: 12px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); }
.overview-kv-item span { display: block; margin-bottom: 4px; color: var(--color-text-tertiary); font-size: 0.76rem; }
.overview-kv-item strong { color: var(--color-text-primary); font-size: 0.86rem; line-height: 1.5; }
.model-overview-block h5 { margin: 0 0 6px; font-size: 0.84rem; color: var(--color-text-tertiary); }
.model-overview-block p { margin: 0; }
.model-overview-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.model-overview-tags span { padding: 4px 9px; border-radius: 999px; background: rgba(24,144,255,0.1); color: var(--color-text-primary); font-size: 0.78rem; }

.model-id-clip { display: inline-block; max-width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-family: var(--font-family-code); font-size: 0.8rem; cursor: pointer; }

@media (max-width: 900px) {
  .toolbar { align-items: flex-start; flex-direction: column; }
  .model-overview-grid { grid-template-columns: 1fr; }
  .model-overview-kv { grid-template-columns: 1fr; }
}
</style>
