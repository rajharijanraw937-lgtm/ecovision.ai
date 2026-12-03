// The API stores times in UTC but sends them without a zone ("2026-12-03T08:59:55"), which browsers read as
// local time. Mark them as UTC so every page shows the user's own clock time.
const NAIVE_ISO = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?$/

export function markUtc<T>(value: T): T {
  if (typeof value === 'string') return (NAIVE_ISO.test(value) ? `${value}Z` : value) as T
  if (Array.isArray(value)) return value.map(markUtc) as T
  if (value && typeof value === 'object' && Object.getPrototypeOf(value) === Object.prototype) {
    for (const k of Object.keys(value)) (value as Record<string, unknown>)[k] = markUtc((value as Record<string, unknown>)[k])
  }
  return value
}
