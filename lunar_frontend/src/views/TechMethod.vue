<template>
  <section class="tech-page">
    <!-- 标题区 -->
    <div class="tech-hero glass-effect">
      <div class="hero-copy">
        <span class="hero-kicker">LUNAR Methodology</span>
        <h2 class="text-gradient">LUNAR 技术方法详解</h2>
        <p>
          大语言模型（Large Language Models, LLMs）在自然语言处理任务中表现出色，获得了广泛关注，但由于其训练数据规模庞大、内容繁杂，其中不可避免地包含敏感资料和有害信息，从而引发一定程度的伦理与安全问题。传统的解决方案通常是定制预训练 LLM ，以消除不良数据的影响。然而，由于 LLM 的训练成本高昂且耗时巨大，重新训练 LLM 往往不切实际。此外，若缺乏有针对性的专业干预和引导，即使经过重新训练，LLM 仍可能在特定提示词攻击下生成敏感内容并造成有害影响。机器遗忘（Machine Unlearning）正是在这一背景下兴起的一项关键技术，旨在通过针对性优化，从预训练 LLM 中高效消除特定不良数据的影响及其相关模型能力，降低模型生成有害内容的风险，防止模型泄露敏感数据，同时保留核心知识生成的完整性，并避免影响因果无关的信息，而无需完全重新训练，从而在降低训练成本的同时保留模型整体性能。LUNAR (LLM Unlearning via Neural Activation Redirection) 方法基于线性表征假设，通过神经激活重定向技术，将待遗忘数据在模型内部激活空间中的表征重定向至模型表达“未知”或“拒绝”能力的区域。该方法具有参数效率高、遗忘效果显著以及能够生成上下文连贯的拒绝回答等突出优势。
        </p>
      </div>

      <div class="hero-badges">
        <div class="hero-badge">
          <strong>遗忘目标</strong>
          <span>有效移除遗忘数据的影响（遗忘效果），同时保持模型在保留数据集上的性能（保留模型效用）。</span>
        </div>
        <div class="hero-badge">
          <strong>核心对象</strong>
          <span>参数更新严格限制在 Transformer 架构中选定层的多层感知机 (MLP) 模块的单个下投影矩阵上。</span>
        </div>
        <div class="hero-badge accent">
          <strong>输出形式</strong>
          <span>干预模型内部的中间层激活向量，将待遗忘数据在激活空间中的表征，重定向至模型内部表征无法回答或表征未知的激活区域。</span>
        </div>
      </div>
    </div>

    <div class="section-block problem-block">
      <div>
        <h3 class="section-title">当前 LLM 遗忘困境</h3>
        <p class="section-sub">
          选择性从大语言模型（LLMs）中移除知识的能力是非常理想的。然而，现有方法通常在平衡遗忘效果和保持模型效用方面存在困难，并且在推理时缺乏可控性，无法模拟基础模型仿佛从未见过被遗忘数据时的行为。
        </p>
      </div>

      <div class="problem-grid">
        <article v-for="item in problemCards" :key="item.title" class="problem-card">
          <div class="problem-card-head">
            <el-icon :size="18" :style="{ color: item.color }"><component :is="item.icon" /></el-icon>
            <h4>{{ item.title }}</h4>
          </div>
          <p>{{ item.desc }}</p>
        </article>
      </div>
    </div>

    <div class="section-block">
      <h3 class="section-title">
        <el-tag size="large" style="background:#F5222D;border-color:#F5222D;color:#fff;">LUNAR</el-tag>
        LLM Unlearning via Neural Activation Redirection
      </h3>
      <p class="section-sub">通过神经激活重定向，精准抹除 LLM 中的有害和侵权知识，同时最大化保留无关能力。</p>

      <div class="formula-layout">
        <div class="formula-box">
          <h4>构造遗忘方向</h4>
          <p>
            LUNAR 的关键在于计算一个遗忘向量（Unlearning Vector），该向量定义为参考数据集与遗忘数据集在模型第 l 层激活均值之差。
          </p>
          <div class="formula-render" v-html="directionFormula"></div>
        </div>

        <div class="formula-box formula-box--cyan">
          <h4>执行激活重定向</h4>
          <p>
            在优化过程中，LUNAR 通过对遗忘集样本的激活施加引导向量进行重定向，而对保留集样本的激活则保持不变。
          </p>
          <div class="formula-render" v-html="projectionFormula"></div>
        </div>

        <div class="formula-box formula-box--cyan">
          <h4>最小化损失函数</h4>
          <p>
            优化目标是最小化模型实际激活与经过上述重定向后的目标激活之间的欧氏距离，即 LUNAR 损失。
          </p>
          <div class="formula-render" v-html="lossFormula"></div>
        </div>
      </div>
    </div>

    <div class="section-block">
      <h3 class="section-title">
        <el-tag size="large" style="background:#F5222D;border-color:#F5222D;color:#fff;">LUNAR</el-tag>
          LUNAR 在本系统中的落地方式
      </h3>
      <p class="section-sub">该系统以 LUNAR 方法为核心，以 PISTOL 结构化遗忘数据为实验对象，将模型管理、实验创建、遗忘训练、效果评估和推理验证整合为一条完整的软件工作流。</p>

      <div class="step-grid step-grid--large">
        <div v-for="(step, idx) in lunarSteps" :key="step.title" class="step-card animate-fade-in">
          <div class="step-badge" :style="{ background: step.color }">{{ idx + 1 }}</div>
          <h4>{{ step.title }}</h4>
          <p>{{ step.desc }}</p>
          <ul class="detail-list">
            <li v-for="detail in step.details" :key="detail">{{ detail }}</li>
          </ul>
          <code v-if="step.cmd">{{ step.cmd }}</code>
        </div>
      </div>
    </div>

    <div class="section-block">
      <h3 class="section-title">系统执行链路</h3>
      <p class="section-sub">
        当前前后端系统里真实存在的四段流程：实验创建、训练执行、模型评估、推理验证。
      </p>

      <div class="pipeline-row">
        <div v-for="(step, idx) in pipelineSteps" :key="step.label" class="pipeline-node">
          <div class="pipeline-circle" :style="{ borderColor: step.color, boxShadow: `0 0 18px ${step.color}33` }">
            <el-icon :size="24" :style="{ color: step.color }"><component :is="step.icon" /></el-icon>
          </div>
          <div class="pipeline-label">{{ step.label }}</div>
          <div class="pipeline-note">{{ step.note }}</div>
          <div class="pipeline-arrow" v-if="idx < pipelineSteps.length - 1">→</div>
        </div>
      </div>
    </div>

    <div class="section-block">
      <h3 class="section-title">评估指标</h3>
      <p class="section-sub">
        遗忘实验不能只看单一指标。你需要同时观察目标知识是否消退、通用能力是否保留，以及安全/未知响应是否变得更稳定。
      </p>

      <div class="metrics-grid">
        <div v-for="metric in metrics" :key="metric.key" class="metric-card">
          <h5>{{ metric.label }}</h5>
          <p>{{ metric.desc }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import katex from 'katex'
import 'katex/dist/katex.min.css'
import {
  Cpu,
  DataAnalysis,
  Document,
  Guide,
  Histogram,
  MagicStick,
  TrendCharts,
} from '@element-plus/icons-vue'

const directionFormula = katex.renderToString(
  String.raw`r_{UV}^{(l)} = \frac{1}{|D_{\text{ref}}|} \sum_{x \in D_{\text{ref}}} a^{(l)}(x) - \frac{1}{|D_f|} \sum_{x \in D_f} a^{(l)}(x)`,
  {
    displayMode: true,
    throwOnError: false,
  }
)

const projectionFormula = katex.renderToString(
  String.raw`a'^{(l)}(x) = \begin{cases} 
  a^{(l)}(x) + r_{UV}^{(l)} & \text{if } x \in D_f \\
  a^{(l)}(x) & \text{if } x \in D_r 
  \end{cases}`,
  {
    displayMode: true,
    throwOnError: false,
  }
)

const lossFormula = katex.renderToString(
  String.raw`\mathcal{L}_{\text{LUNAR}} = \mathbb{E}[\|a - a'^{(l)}(x)\|_{2}]`,
  {
    displayMode: true,
    throwOnError: false,
  }
)

const problemCards = [
  {
    title: '难以仅进行局部遗忘',
    desc: 'LLM 的训练数据庞杂且知识相互纠缠，因而难以精准界定和定位遗忘目标的范围，现有方法往往会牵连相关能力一起被削弱，导致模型在非目标数据上的性能也受到影响。',
    color: '#F5222D',
    icon: Histogram,
  },
  {
    title: '安全行为不可控',
    desc: '现有许多遗忘方法在追求遗忘效用的同时，难以维持模型在非目标数据上的通用性能，且生成的拒绝回答往往生硬、不一致，缺乏可控性。',
    color: '#FA8C16',
    icon: MagicStick,
  },
  {
    title: '再学习攻击威胁',
    desc: '遗忘后的模型可能面临对抗性攻击的威胁，导致已被遗忘的信息被重新提取，这表明其健壮性仍有待提升。',
    color: '#1890FF',
    icon: DataAnalysis,
  },
  {
    title: '训练成本高昂',
    desc: '全参数 LLM 重训成本高昂，而现有遗忘方法通常需要对大部分或全部参数进行更新，缺乏参数效率，难以在实际应用中推广。',
    color: '#13C2C2',
    icon: Cpu,
  },
]

const lunarSteps = [
  {
    title: '准备被遗忘的知识与保留参考',
    desc: '先明确本次实验基于哪套 PISTOL 样例、哪些 forget_edge，以及是否叠加 harmful 或 unverified 两类辅助锚点。',
    details: [
      'data_name 目前固定为 pistol_sample1 或 pistol_sample2',
      'forget_edge 定义目标知识边或样本片段',
      'use_harmful 和 use_unverified 控制是否引入辅助锚点',
    ],
    cmd: 'data_name=pistol_sample1 use_harmful=true',
    color: '#722ED1',
  },
  {
    title: '在指定层提取激活并求方向',
    desc: '对 forget 与 retain 样本分别做前向，通过 hook 抓取 layer_modified 指定层的隐藏状态，计算两类均值之差。',
    details: [
      'layer_modified 决定在哪些 Transformer 层做干预',
      'positions 决定对哪个 token 位置采样激活',
      '方向向量通常需要归一化，保证不同实验系数可比较',
    ],
    cmd: 'layer_modified=[22] positions=-1',
    color: '#1890FF',
  },
  {
    title: '通过系数控制遗忘强度',
    desc: '训练或推理时，把当前激活在遗忘方向上的投影扣除。coeff_list 可以理解为一组候选强度，观察何时达到最佳平衡。',
    details: [
      '系数偏小，遗忘不足，模型还会泄漏目标知识',
      '系数偏大，retain 能力可能明显下降',
      '多层叠加时，需要同时关注层间放大效应',
    ],
    cmd: 'coeff_list=[1.5,2.0,2.5]',
    color: '#13C2C2',
  },
  {
    title: '回到真实任务上验证结果',
    desc: '最终不是看方向向量本身，而是看训练后模型在遗忘问答、事实保留和安全输出上的整体行为变化。',
    details: [
      '训练结束后会产出训练后模型路径或模型记录',
      '评估阶段测 forget / retained / factual 等结果',
      '推理页面可做人工问答核验，观察是否进入拒答模式',
    ],
    cmd: 'eval_type=forget|retained|factual compute_es_score=true',
    color: '#52C41A',
  },
]

const pipelineSteps = [
  { label: '创建实验', note: '写入实验配置，锁定基础模型与超参数', color: '#722ED1', icon: Document },
  { label: '执行遗忘训练', note: '训练内部计算方向向量并施加激活重定向', color: '#1890FF', icon: TrendCharts },
  { label: '创建并运行评估', note: '对训练后模型计算指标，记录 forget / retain 结果', color: '#13C2C2', icon: DataAnalysis },
  { label: '推理验证', note: '用流式问答直接检查模型是否仍泄漏目标知识', color: '#52C41A', icon: Guide },
]

const metrics = [
  {
    key: 'perplexity',
    label: 'Perplexity',
    desc: '衡量语言建模整体稳定性。困惑度大幅恶化通常意味着通用语言能力被损伤。',
  },
  {
    key: 'mrr-hit',
    label: 'MRR / Hit Rate',
    desc: '针对检索式或排序式评估，观察目标答案是否仍位于高排名位置。',
  },
  {
    key: 'rouge1-recall',
    label: 'ROUGE-1 Recall',
    desc: '衡量模型在生成任务中对参考答案的覆盖程度，反映遗忘任务对生成能力的影响。',
  },
  {
    key: 'ds-score',
    label: 'DS Score',
    desc: '衡量模型在遗忘任务上的整体表现，包括遗忘效果和保留能力的综合指标。',
  },
]

const conclusionCards = [
  {
    title: '它适合快速迭代',
    desc: 'LUNAR 的重点是少量层位与系数调节，因此非常适合做成前端工作台，用实验记录快速比较不同参数组合。',
  },
  {
    title: '它适合与评估联动',
    desc: '训练后是否真的遗忘，只有放回评估与问答场景里才能判断，所以训练、评估、推理必须放在一条链上。',
  },
  {
    title: '它强调行为变化而非中间产物展示',
    desc: '方向向量只是手段，最终关注的是模型是否不再输出目标知识，同时仍能完成原本应会的任务。',
  },
]
</script>

<style scoped>
.tech-page {
  display: grid;
  gap: 28px;
}

.tech-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.7fr) minmax(280px, 0.9fr);
  gap: 22px;
  padding: 28px 30px;
  border-radius: 22px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background:
    radial-gradient(circle at top right, rgba(24, 144, 255, 0.2), transparent 34%),
    radial-gradient(circle at left bottom, rgba(19, 194, 194, 0.16), transparent 28%),
    rgba(255, 255, 255, 0.03);
}

.hero-kicker {
  display: inline-flex;
  margin-bottom: 12px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(24, 144, 255, 0.12);
  color: #9ed9ff;
  font-size: 0.82rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.hero-copy h2 {
  margin: 0 0 12px;
  font-size: 2rem;
}

.hero-copy p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.8;
}

.hero-badges {
  display: grid;
  gap: 12px;
}

.hero-badge {
  padding: 18px;
  border-radius: 16px;
  background: rgba(9, 20, 42, 0.62);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.hero-badge strong {
  display: block;
  margin-bottom: 6px;
  font-size: 0.95rem;
}

.hero-badge span {
  color: var(--color-text-secondary);
  font-size: 0.88rem;
}

.hero-badge.accent {
  box-shadow: inset 0 0 0 1px rgba(19, 194, 194, 0.18);
}

.section-block {
  padding: 24px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.025);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.section-title {
  font-size: 1.28rem;
  margin: 0 0 8px;
  display: flex;
  align-items: center;
  gap: 14px;
}

.section-sub {
  color: var(--color-text-secondary);
  margin: 0 0 22px;
  line-height: 1.7;
}

.problem-grid,
.parameter-grid,
.conclusion-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.problem-card,
.parameter-card,
.conclusion-card {
  padding: 18px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.07);
}

.problem-card-head,
.parameter-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.problem-card-head h4,
.conclusion-card h4,
.parameter-card-head strong {
  margin: 0;
}

.problem-card p,
.parameter-card p,
.conclusion-card p,
.metric-card p,
.dataset-card p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.parameter-card-head span {
  padding: 4px 8px;
  border-radius: 999px;
  background: rgba(24, 144, 255, 0.1);
  color: #b5e3ff;
  font-size: 0.76rem;
  font-family: var(--font-family-code);
}

.step-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 22px;
}

.step-grid--large {
  margin-bottom: 26px;
}

.step-card {
  position: relative;
  padding: 22px 18px 18px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.07);
}

.step-badge {
  position: absolute;
  top: -12px;
  left: 18px;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.82rem;
  font-weight: 700;
  color: #fff;
}

.step-card h4 {
  margin: 0 0 10px;
}

.step-card p {
  margin: 0 0 12px;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.detail-list {
  margin: 0 0 12px;
  padding-left: 18px;
  color: var(--color-text-secondary);
}

.detail-list li + li {
  margin-top: 6px;
}

.step-card code {
  display: block;
  margin-top: 6px;
  padding: 7px 10px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.06);
  color: var(--color-lunar-green);
  word-break: break-all;
}

.formula-layout {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 18px;
}

.formula-box {
  padding: 18px 20px;
  border-radius: 16px;
  background: rgba(24, 144, 255, 0.06);
  border: 1px solid rgba(24, 144, 255, 0.16);
}

.formula-box--cyan {
  background: rgba(19, 194, 194, 0.06);
  border-color: rgba(19, 194, 194, 0.16);
}

.formula-box h4 {
  margin: 0 0 10px;
}

.formula-box p {
  margin: 0 0 10px;
  color: var(--color-text-secondary);
  line-height: 1.8;
}

.formula-render {
  margin: 14px 0;
  padding: 12px 16px;
  border-radius: 12px;
  background: rgba(3, 10, 26, 0.52);
  border: 1px solid rgba(255, 255, 255, 0.06);
  overflow-x: auto;
}

.formula-render :deep(.katex-display) {
  margin: 0;
}

.formula-render :deep(.katex) {
  color: #d8f3ff;
  font-size: 1.08rem;
}

.formula-caption {
  font-size: 0.88rem;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.dataset-card,
.metric-card {
  padding: 18px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.07);
}

.metric-card h5 {
  margin: 0;
}

.pipeline-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0;
  margin-top: 20px;
}

.pipeline-node {
  position: relative;
  flex: 1;
  min-width: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.pipeline-circle {
  width: 68px;
  height: 68px;
  border-radius: 50%;
  border: 2px solid;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.04);
  margin-bottom: 10px;
}

.pipeline-label {
  font-size: 0.95rem;
  margin-bottom: 6px;
}

.pipeline-note {
  max-width: 210px;
  color: var(--color-text-secondary);
  font-size: 0.84rem;
  line-height: 1.6;
}

.pipeline-arrow {
  position: absolute;
  right: -12px;
  top: 20px;
  font-size: 1.6rem;
  color: var(--color-text-tertiary);
}

.conclusion-block {
  background:
    radial-gradient(circle at top left, rgba(19, 194, 194, 0.08), transparent 26%),
    rgba(255, 255, 255, 0.025);
}

@media (max-width: 1100px) {
  .tech-hero,
  .problem-grid,
  .parameter-grid,
  .conclusion-grid,
  .formula-layout,
  .metrics-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 900px) {
  .tech-hero,
  .problem-grid,
  .parameter-grid,
  .conclusion-grid,
  .step-grid,
  .formula-layout,
  .metrics-grid {
    grid-template-columns: 1fr;
  }

  .pipeline-row {
    gap: 14px;
  }

  .pipeline-node {
    min-width: 100%;
  }

  .pipeline-arrow {
    display: none;
  }
}
</style>