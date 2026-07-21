import { useState } from 'react'

import { Card } from '../layout/Card'
import { CardSkeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import { useFilters } from '../../state/filterStore'
import type { HeadlineNumbers as HeadlineNumbersType } from '../../api/types'
import { formatInrFull } from '../../lib/formatters'

function MethodologyDrawer({ data, kind }: { data: HeadlineNumbersType; kind: 'hours' | 'inr' }) {
  const [open, setOpen] = useState(false)
  return (
    <div>
      <button
        onClick={() => setOpen((v) => !v)}
        style={{
          fontSize: '0.75rem',
          color: 'var(--series-1)',
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          padding: 0,
          marginTop: 4,
        }}
      >
        {open ? 'hide methodology' : 'how is this calculated?'}
      </button>
      {open && (
        <div
          style={{
            marginTop: 8,
            fontSize: '0.8125rem',
            lineHeight: 1.55,
            color: 'var(--text-secondary)',
            background: 'var(--surface-2)',
            border: '1px solid var(--gridline)',
            borderRadius: 'var(--radius-sm)',
            padding: '0.75rem',
          }}
        >
          <p style={{ marginBottom: 6 }}>{data.methodology.formula}</p>
          <p style={{ marginBottom: 6 }}>
            Observed logging window: {data.methodology.observed_period_days} days, scaled ×
            {data.methodology.scale_factor_to_30_day_month.toFixed(2)} to a 30-day month.
          </p>
          {kind === 'inr' && data.methodology.excluded_employees_no_compensation_record.length > 0 && (
            <p style={{ marginBottom: 6 }}>
              Excluded (no HRMS compensation record):{' '}
              {data.methodology.excluded_employees_no_compensation_record.join(', ')}
            </p>
          )}
          <p style={{ color: 'var(--text-muted)' }}>{data.methodology.note}</p>
        </div>
      )}
    </div>
  )
}

export function HeadlineNumbers() {
  const filters = useFilters()
  const { data, isLoading, isError, error } = useAggregate<HeadlineNumbersType>('headline', filters)

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1rem' }}>
      <Card title="Recoverable time" id="headline-hours">
        {isLoading && <CardSkeleton />}
        {isError && <ErrorNote message={(error as Error).message} />}
        {data && (
          <>
            <span className="tabular" style={{ fontSize: '2.5rem', fontWeight: 600 }}>
              {data.hours_per_month.toLocaleString('en-IN')}
              <span style={{ fontSize: '1rem', fontWeight: 500, color: 'var(--text-muted)', marginLeft: 6 }}>
                hrs / month
              </span>
            </span>
            <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>
              Estimated hours recoverable through automation, weighted by each task category's feasibility score.
            </p>
            <MethodologyDrawer data={data} kind="hours" />
          </>
        )}
      </Card>

      <Card title="Recoverable cost" id="headline-inr">
        {isLoading && <CardSkeleton />}
        {isError && <ErrorNote message={(error as Error).message} />}
        {data && (
          <>
            <span className="tabular" style={{ fontSize: '2.5rem', fontWeight: 600 }}>
              {formatInrFull(data.inr_per_month)}
              <span style={{ fontSize: '1rem', fontWeight: 500, color: 'var(--text-muted)', marginLeft: 6 }}>
                / month
              </span>
            </span>
            <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>
              Same recoverable minutes, priced using each employee's HRMS-derived ₹/minute rate.
            </p>
            <MethodologyDrawer data={data} kind="inr" />
          </>
        )}
      </Card>
    </div>
  )
}

function ErrorNote({ message }: { message: string }) {
  return <p style={{ color: 'var(--status-critical)', fontSize: '0.8125rem' }}>Couldn't load: {message}</p>
}