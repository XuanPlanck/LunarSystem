import api, { unwrap } from './index'

const normalizePagination = (pageOrParams = 1) => {
  if (typeof pageOrParams === 'object' && pageOrParams !== null) {
    const params = {
      page: Number(pageOrParams.page ?? 1),
    }
    const resolvedPageSize = pageOrParams.page_size ?? pageOrParams.pageSize
    if (resolvedPageSize != null) {
      params.page_size = Number(resolvedPageSize)
    }
    return params
  }

  return {
    page: Number(pageOrParams ?? 1),
  }
}

export const listModels = (pageOrParams = 1) => api.get('/model/get_all', {
  params: normalizePagination(pageOrParams),
}).then(unwrap)

export const getModel = (modelId) => api.get('/model/get', {
  params: {
    model_id: Number(modelId),
  },
}).then(unwrap)
