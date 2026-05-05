<template>
  <header class="app-header">
    <!-- 左侧面包屑 -->
    <el-breadcrumb separator="/" class="breadcrumb">
      <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item v-if="route.name !== 'Home'" class="bc-current">
        {{ routeLabel }}
      </el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 页面主标题 -->
    <h2 class="header-title">{{ routeLabel }}</h2>
    <p class="header-sub">{{ routeDesc }}</p>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const ROUTE_META = {
  Home:         { label: 'LUNAR 复现平台',   desc: '大模型机器遗忘 LUNAR 方法复现系统' },
  TechMethod:   { label: '技术方法',         desc: 'PISTOL 微调 → 方向向量计算 → LUNAR 遗忘三阶段流程' },
  Datasets:     { label: '数据集资源',       desc: '查看当前复现实验使用的数据集、用途与角色分工' },
  Models:       { label: '模型管理',         desc: '介绍复现使用的四个模型并加载用于实验的微调模型' },
  Inference:    { label: '模型对话',         desc: '选择已登记模型，发起连续问答并观察流式输出内容' },
  Training:     { label: '交互式遗忘工作台',  desc: '参数调优、实时遗忘训练与训练评估一体化面板' },
  Evaluation:   { label: '评估结果',         desc: '查询并对比各实验的遗忘质量指标' },
  Experiments:  { label: '实验列表',         desc: '查看历史实验的输入配置、运行状态和保存结果' },
}

const routeLabel = computed(() => ROUTE_META[route.name]?.label ?? route.name ?? '')
const routeDesc  = computed(() => ROUTE_META[route.name]?.desc  ?? '')

</script>

<style scoped>
.app-header {
  display: flex;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 2px 14px;
  position: relative;
  padding: 10px 0 12px;
  padding-right: 180px;
  border-bottom: 1px solid rgba(255,255,255,0.07);
}

.breadcrumb { 
  width: 100%; 
  font-size: 1.0rem; 
  margin: 10px 30px 5px;
}

.bc-current { 
  color: var(--color-lunar-cyan); 
}

.header-title { 
  margin: 5px 30px 5px; 
  font-size: 1.8rem; 
  font-weight: 700; 
  color: var(--color-text-primary); 
  flex: 1; 
  min-width: 200px; 
}

.header-sub { 
  margin: 5px 30px 5px; 
  font-size: 1.0rem; 
  color: var(--color-text-secondary); 
  width: 100%; 
}
</style>
