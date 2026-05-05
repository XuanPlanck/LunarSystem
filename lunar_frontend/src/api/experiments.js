import api, { unwrap } from './index'

const normalizePagination = (pageOrParams = 1, pageSize = 10) => {
  if (typeof pageOrParams === 'object' && pageOrParams !== null) {
    return {
      page: Number(pageOrParams.page ?? 1),
      page_size: Number(pageOrParams.page_size ?? pageOrParams.pageSize ?? 10),
    }
  }

  return {
    page: Number(pageOrParams ?? 1),
    page_size: Number(pageSize ?? 10),
  }
}

export const createExperiment = (params) => api.post('/experiment/create', params).then(unwrap)

export const trainExperiment = (experimentId) => api.post('/experiment/train', {
  experiment_id: Number(experimentId),
}, {
  timeout: 0,
}).then(unwrap)

export const listExperiments = (pageOrParams = 1, pageSize = 10) => api.get('/experiment/get_all', {
  params: normalizePagination(pageOrParams, pageSize),
}).then(unwrap)

export const getExperiment = (experimentId) => api.get('/experiment/get', {
  params: {
    experiment_id: Number(experimentId),
  },
}).then(unwrap)

export const connectTrainingWebSocket = (experimentId, handlers = {}) => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const baseURL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')
  
  let wsUrl = ''
  if (baseURL.startsWith('http')) {
    wsUrl = baseURL.replace(/^http/, 'ws') + `/experiment/ws/train?experiment_id=${experimentId}`
  } else {
    wsUrl = `${protocol}//${window.location.host}${baseURL}/experiment/ws/train?experiment_id=${experimentId}`
  }

  const ws = new WebSocket(wsUrl)

  ws.onopen = (event) => {
    console.log(`WebSocket 连上啦: experiment_id=${experimentId}`)
    handlers.onOpen?.(event)
  }

  ws.onmessage = (event) => {
    handlers.onMessage?.(event.data)
  }

  ws.onerror = (error) => {
    console.error('WebSocket 发生错误:', error)
    handlers.onError?.(error)
  }

  ws.onclose = (event) => {
    console.log('WebSocket 连接关闭')
    handlers.onClose?.(event)
  }

  return () => {
    if (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING) {
      ws.close()
    }
  }
}

export const wsTrain = connectTrainingWebSocket
