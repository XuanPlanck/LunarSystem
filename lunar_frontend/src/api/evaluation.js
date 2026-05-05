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

export const createEvaluation = (params) => api.post('/evaluation/create', params).then(unwrap)

export const runEvaluation = (evaluationId) => api.post('/evaluation/evaluate', {
    evaluation_id: Number(evaluationId),
}, {
    timeout: 0,
}).then(unwrap)

export const getEvaluation = (modelId) => api.get('/evaluation/get', {
    params: {
        model_id: Number(modelId),
    },
}).then(unwrap)

export const getEvaluationResults = (evaluationId) => api.get('/evaluation/results', {
    params: {
        evaluation_id: Number(evaluationId),
    },
}).then(unwrap)

export const listEvaluations = (pageOrParams = 1, pageSize = 10) => api.get('/evaluation/get_all', {
    params: normalizePagination(pageOrParams, pageSize),
}).then(unwrap)

export const connectEvaluationWebSocket = (evaluationId, handlers = {}) => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const baseURL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')

    let wsUrl = ''
    if (baseURL.startsWith('http')) {
        wsUrl = baseURL.replace(/^http/, 'ws') + `/evaluation/ws/evaluate?evaluation_id=${evaluationId}`
    } else {
        wsUrl = `${protocol}//${window.location.host}${baseURL}/evaluation/ws/evaluate?evaluation_id=${evaluationId}`
    }

    const ws = new WebSocket(wsUrl)

    ws.onopen = (event) => {
        handlers.onOpen?.(event)
    }
    ws.onmessage = (event) => {
        handlers.onMessage?.(event.data)
    }
    ws.onerror = (error) => {
        handlers.onError?.(error)
    }
    ws.onclose = (event) => {
        handlers.onClose?.(event)
    }

    return () => {
        if (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING) {
            ws.close()
        }
    }
}

export const wsEvaluate = connectEvaluationWebSocket
