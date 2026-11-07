export type HealthStatus = 'ok' | 'degraded' | 'down' | 'not_configured'

export interface HealthCheck {
  key: string
  name: string
  status: HealthStatus
  detail: string
  latency_ms: number | null
  checked_at: string
  latest?: { time: string; path: string | null; error: string | null }[]
}

export interface HealthResponse {
  overall: 'ok' | 'degraded' | 'down'
  checks: HealthCheck[]
}
