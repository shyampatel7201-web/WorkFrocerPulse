import { useState } from 'react'

import { exportElementAsPng } from '../../lib/exportSummary'

export function ExportButton() {
  const [state, setState] = useState<'idle' | 'exporting' | 'error'>('idle')

  async function handleClick() {
    setState('exporting')
    try {
      // Two animation frames give the off-screen ExecutiveSummaryLayout time
      // to finish its own data-driven re-render with the current filters
      // before it gets rasterized.
      await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)))
      await exportElementAsPng('executive-summary', `workforce-pulse-summary-${Date.now()}.png`)
      setState('idle')
    } catch (err) {
      console.error('Export failed', err)
      setState('error')
    }
  }

  return (
    <button
      onClick={handleClick}
      disabled={state === 'exporting'}
      style={{
        fontSize: '0.8125rem',
        padding: '8px 14px',
        borderRadius: 'var(--radius-sm)',
        border: '1px solid var(--gridline)',
        background: state === 'error' ? 'color-mix(in srgb, var(--status-critical) 12%, transparent)' : 'var(--surface-2)',
        color: state === 'error' ? 'var(--status-critical)' : 'var(--text-primary)',
        cursor: state === 'exporting' ? 'wait' : 'pointer',
        fontWeight: 500,
      }}
    >
      {state === 'exporting' ? 'Exporting…' : state === 'error' ? 'Export failed — retry' : 'Export summary (PNG)'}
    </button>
  )
}