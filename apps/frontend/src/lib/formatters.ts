export function formatInr(value: number): string {
  if (Math.abs(value) >= 100_000) {
    return `₹${(value / 100_000).toFixed(1)}L`
  }
  if (Math.abs(value) >= 1_000) {
    return `₹${(value / 1_000).toFixed(1)}K`
  }
  return `₹${Math.round(value).toLocaleString('en-IN')}`
}

export function formatInrFull(value: number): string {
  return `₹${Math.round(value).toLocaleString('en-IN')}`
}

export function formatHours(minutes: number): string {
  return `${(minutes / 60).toFixed(1)}h`
}

export function formatPercent(value: number | null | undefined, digits = 0): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${(value * 100).toFixed(digits)}%`
}

export function formatMinutes(value: number): string {
  if (value >= 60) return `${(value / 60).toFixed(1)}h`
  return `${Math.round(value)}m`
}