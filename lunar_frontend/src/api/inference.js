export const streamInference = async (modelId, question, handlers = {}) => {
	const baseUrl = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')
	const prompt = String(question || '').trim()

	if (!prompt) {
		throw new Error('请输入推理问题')
	}

	const response = await fetch(`${baseUrl}/inference/infer`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			'Accept': 'application/x-ndjson',
		},
		body: JSON.stringify({
			model_id: Number(modelId),
			question: prompt,
		}),
	})

	if (!response.ok) {
		let message = '流式推理失败'
		try {
			const errorPayload = await response.json()
			message = errorPayload?.detail || errorPayload?.message || message
		} catch (_error) {
			message = response.statusText || message
		}
		throw new Error(message)
	}

	const contentType = response.headers.get('content-type') || ''
	if (!contentType.includes('x-ndjson')) {
		const text = await response.text()
		throw new Error(`服务端返回非流式错误: ${text}`)
	}

	const reader = response.body?.getReader()
	if (!reader) throw new Error('浏览器不支持流式响应读取')

	const decoder = new TextDecoder('utf-8')
	let buffer = ''

	try {
		while (true) {
			const { value, done } = await reader.read()
			buffer += decoder.decode(value || new Uint8Array(), { stream: !done })
			const lines = buffer.split(/\r?\n/)
			buffer = lines.pop() || ''

			for (const line of lines) {
				if (!line.trim()) continue

				let event
				try {
					event = JSON.parse(line)
				} catch (parseError) {
					console.warn('解析 NDJSON 行失败:', line, parseError)
					continue
				}

				if (event.type === 'start') handlers.onStart?.(event)
				else if (event.type === 'delta') handlers.onDelta?.(event.delta, event)
				else if (event.type === 'done') handlers.onDone?.(event.text, event)
				else if (event.type === 'error') {
					handlers.onError?.(event)
					throw new Error(event.message || '推理流异常中断')
				}
			}

			if (done) break
		}

		if (buffer.trim()) {
			const event = JSON.parse(buffer)
			if (event.type === 'delta') handlers.onDelta?.(event.delta, event)
			else if (event.type === 'done') handlers.onDone?.(event.text, event)
			else if (event.type === 'error') {
				handlers.onError?.(event)
				throw new Error(event.message || '推理流异常中断')
			}
		}
	} finally {
		reader.releaseLock()
	}
}
