import { Card } from '../layout/Card'
import { Skeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import type { Anomaly } from '../../api/types'

function AnomalyIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <path
        d="M8 1.5 15 14H1L8 1.5Z"
        stroke="var(--status-warning)"
        strokeWidth="1.5"
        strokeLinejoin="round"
        fill="color-mix(in srgb, var(--status-warning) 15%, transparent)"
      />
      <path d="M8 6.5V9.5" stroke="var(--status-warning)" strokeWidth="1.5" strokeLinecap="round" />
      <circle cx="8" cy="11.5" r="0.9" fill="var(--status-warning)" />
    </svg>
  )
}

export function AnomalyCallout() {
  const { data, isLoading, isError, error } = useAggregate<{ anomalies: Anomaly[] }>('anomaly', {})

  return (
    <Card title="Anomalies to check" id="anomalies">
      {isLoading && <Skeleton height={100} />}
      {isError && <p style={{ color: 'var(--status-critical)', fontSize: '0.8125rem' }}>Couldn't load: {(error as Error).message}</p>}
      {data && data.anomalies.length === 0 && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>No anomalies flagged.</p>
      )}
      {data && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {data.anomalies.map((a, i) => (
            <div
              key={i}
              style={{
                display: 'flex',
                gap: 8,
                padding: '0.625rem 0.75rem',
                borderRadius: 'var(--radius-sm)',
                background: 'color-mix(in srgb, var(--status-warning) 8%, transparent)',
                border: '1px solid color-mix(in srgb, var(--status-warning) 30%, transparent)',
              }}
            >
              <div style={{ paddingTop: 2 }}>
                <AnomalyIcon />
              </div>
              <div>
                <div style={{ fontSize: '0.8125rem', fontWeight: 600, marginBottom: 2 }}>{a.title}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{a.justification}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  )
}