import { useState, type ReactNode } from 'react'
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import { Card } from '../layout/Card'
import { Skeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import { useFilterStore, useFilters } from '../../state/filterStore'
import type { BreakdownResponse } from '../../api/types'
import { formatInr, formatPercent } from '../../lib/formatters'

type By = 'task' | 'app' | 'department'

const TABS: { key: By; label: string }[] = [
  { key: 'task', label: 'Task category' },
  { key: 'app', label: 'App' },
  { key: 'department', label: 'Department' },
]

function CustomTooltip({ active, payload }: any) {
  if (!active || !payload?.length) return null
  const row = payload[0].payload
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
      <div style={{ fontWeight: 600, marginBottom: 4 }}>{row.group}</div>
      <div>{row.total_hours.toFixed(1)}h logged · {row.row_count} rows</div>
      <div>{formatPercent(row.repetitive_share)} repetitive</div>
      <div>{formatInr(row.total_inr)} attributable cost</div>
      <div style={{ color: 'var(--text-muted)' }}>{row.distinct_employees} employee(s)</div>
    </div>
  )
}

export function BreakdownChart() {
  const [by, setBy] = useState<By>('task')
  const filters = useFilters()
  const department = useFilterStore((s) => s.department)
  const taskCategory = useFilterStore((s) => s.task_category)
  const appUsed = useFilterStore((s) => s.app_used)
  const setDepartment = useFilterStore((s) => s.setDepartment)
  const setTaskCategory = useFilterStore((s) => s.setTaskCategory)

  const { data, isLoading, isError, error } = useAggregate<BreakdownResponse>('breakdown', filters, { by })

  const activeValue = by === 'department' ? department : by === 'task' ? taskCategory : appUsed

  function handleBarClick(group: string) {
    if (by === 'department') setDepartment(group)
    if (by === 'task') setTaskCategory(group)
    // app breakdown is informational only — no dedicated app filter slot in the
    // required cross-filter set, deliberately not wired to avoid a filter with
    // no visible effect elsewhere.
  }

  const rows = (data?.rows ?? []).slice(0, 10)

  return (
    <Card
      title="Time-sink breakdown"
      action={
        <div style={{ display: 'flex', gap: 4 }}>
          {TABS.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setBy(tab.key)}
              style={{
                fontSize: '0.75rem',
                padding: '4px 10px',
                borderRadius: 999,
                border: '1px solid var(--gridline)',
                background: by === tab.key ? 'var(--series-1)' : 'transparent',
                color: by === tab.key ? '#fff' : 'var(--text-secondary)',
                cursor: 'pointer',
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>
      }
    >
      {(by === 'department' || by === 'task') && (
        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          Click a bar to filter the rest of the dashboard{by === 'task' ? ' and the employee drill-down list' : ''}.
        </p>
      )}
      {isLoading && <Skeleton height={280} />}
      {isError && <p style={{ color: 'var(--status-critical)', fontSize: '0.8125rem' }}>Couldn't load: {(error as Error).message}</p>}
      {data && rows.length === 0 && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', padding: '1rem 0' }}>
          No activity matches the current filters.
        </p>
      )}
      {data && rows.length > 0 && (
        <ResponsiveContainer width="100%" height={Math.max(220, rows.length * 34)}>
          <BarChart data={rows} layout="vertical" margin={{ left: 8, right: 32, top: 4, bottom: 4 }}>
            <XAxis type="number" hide />
            <YAxis
              type="category"
              dataKey="group"
              width={150}
              tick={{ fontSize: 12, fill: 'var(--text-secondary)' }}
              axisLine={{ stroke: 'var(--baseline)' }}
              tickLine={false}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: 'var(--gridline)', opacity: 0.4 }} />
            <Bar
              dataKey="total_hours"
              radius={[0, 4, 4, 0]}
              maxBarSize={22}
              cursor={by === 'app' ? 'default' : 'pointer'}
              onClick={(entry: any) => handleBarClick(entry.group)}
            >
              <LabelList
                dataKey="total_hours"
                position="right"
                formatter={(v?: ReactNode) => (typeof v === 'number' ? `${v.toFixed(0)}h` : '')}
                style={{ fill: 'var(--text-secondary)', fontSize: 11 }}
              />
              {rows.map((row) => (
                <Cell
                  key={row.group}
                  fill={activeValue === row.group ? 'var(--series-6)' : 'var(--series-1)'}
                  opacity={activeValue && activeValue !== row.group ? 0.45 : 1}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  )
}