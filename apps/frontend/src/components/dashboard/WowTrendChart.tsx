import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { Card } from '../layout/Card'
import { Skeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import { useFilters } from '../../state/filterStore'
import type { WowTrendResponse } from '../../api/types'
import { formatPercent } from '../../lib/formatters'

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  return (
    <div
      style={{
        background: 'var(--surface-2)',
        border: '1px solid var(--gridline)',
        borderRadius: 'var(--radius-sm)',
        padding: '0.5rem 0.75rem',
        fontSize: '0.8125rem',
        boxShadow: 'var(--shadow-card)',
      }}
    >
      <div style={{ fontWeight: 600 }}>Week {label}</div>
      <div>{formatPercent(payload[0].value)} repetitive-task share</div>
    </div>
  )
}

export function WowTrendChart() {
  const filters = useFilters()
  const { data, isLoading, isError, error } = useAggregate<WowTrendResponse>('wowTrend', filters, {
    dimension: 'repetitiveShare',
  })

  return (
    <Card title="Week-over-week repetitive-task share" id="wow-trend">
      {isLoading && <Skeleton height={220} />}
      {isError && <p style={{ color: 'var(--status-critical)', fontSize: '0.8125rem' }}>Couldn't load: {(error as Error).message}</p>}
      {data && data.series.length === 0 && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', padding: '1rem 0' }}>
          No activity matches the current filters.
        </p>
      )}
      {data && data.series.length > 0 && (
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={data.series} margin={{ left: 0, right: 16, top: 8, bottom: 0 }}>
            <CartesianGrid vertical={false} stroke="var(--gridline)" />
            <XAxis
              dataKey="week"
              tickFormatter={(w) => `Week ${w}`}
              tick={{ fontSize: 12, fill: 'var(--text-secondary)' }}
              axisLine={{ stroke: 'var(--baseline)' }}
              tickLine={false}
            />
            <YAxis
              domain={[0, 1]}
              ticks={[0, 0.25, 0.5, 0.75, 1]}
              tickFormatter={(v) => `${Math.round(v * 100)}%`}
              tick={{ fontSize: 12, fill: 'var(--text-secondary)' }}
              axisLine={false}
              tickLine={false}
              width={40}
            />
            <Tooltip content={<CustomTooltip />} />
            <Line
              type="monotone"
              dataKey="repetitive_share"
              stroke="var(--series-1)"
              strokeWidth={2}
              dot={{ r: 4, fill: 'var(--series-1)', stroke: 'var(--surface-1)', strokeWidth: 2 }}
              activeDot={{ r: 5 }}
            />
          </LineChart>
        </ResponsiveContainer>
      )}
      <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
        Weeks are bucketed relative to the start of the logged period, not calendar weeks.
      </p>
    </Card>
  )
}