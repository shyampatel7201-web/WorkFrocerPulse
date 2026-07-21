import type { ChatMessage, ChatResponse, DatasetResponse, Filters } from './types'

const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    })
  } catch {
    throw new Error(`Could not reach the API at ${API_BASE_URL}. Is the backend running?`)
  }

  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = body.detail ?? detail
    } catch {
      // response body wasn't JSON; fall back to statusText
    }
    throw new Error(detail)
  }

  return res.json() as Promise<T>
}

export function getDataset(): Promise<DatasetResponse> {
  return request<DatasetResponse>('/api/dataset')
}

export interface AggregateRequestBody {
  type: 'headline' | 'breakdown' | 'ranking' | 'employeeProfile' | 'wowTrend' | 'anomaly'
  filters?: Filters
  params?: Record<string, unknown>
}

export function postAggregate<T>(body: AggregateRequestBody): Promise<T> {
  return request<T>('/api/aggregate', { method: 'POST', body: JSON.stringify(body) })
}

export function postChat(messages: ChatMessage[]): Promise<ChatResponse> {
  return request<ChatResponse>('/api/assistant/chat', {
    method: 'POST',
    body: JSON.stringify({ messages }),
  })
}