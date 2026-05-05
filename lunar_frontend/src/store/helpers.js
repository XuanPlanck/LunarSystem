import { STATUS_COLOR } from '@/store/index'

export const statusColor = (status) => STATUS_COLOR[status] ?? 'default'

export const statusLabel = (status) => {
  const labels = {
    pending: '等待中',
    running: '运行中',
    completed: '已完成',
    failed: '失败',
  }
  return labels[status] ?? status
}

export const formatProgress = (val) => `${Math.round((val ?? 0) * 100)}%`

export const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { hour12: false })
}

export const formatTime = (seconds) => {
  if (seconds == null) return '-'
  if (seconds < 60) return `${seconds.toFixed(1)}s`
  return `${Math.floor(seconds / 60)}m ${Math.round(seconds % 60)}s`
}
