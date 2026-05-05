// 任务状态
export const TASK_STATUS = {
  PENDING: 'pending',
  RUNNING: 'running',
  COMPLETED: 'completed',
  FAILED: 'failed',
}

// 颜色映射
export const STATUS_COLOR = {
  pending: 'info',
  running: 'warning',
  completed: 'success',
  failed: 'danger',
}

// 支持的模型类型
export const MODEL_TYPES = ['llama3', 'gemma', 'phi', 'qwen']

// PISTOL 遗忘方法
export const FORGET_METHODS = ['gradient_ascent', 'gradient_difference', 'kl_divergence', 'dpo']

// API 基础 URL
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'
