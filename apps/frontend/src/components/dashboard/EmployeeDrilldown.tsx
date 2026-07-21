import { useEffect, useMemo, useState } from 'react'

import { Card } from '../layout/Card'
import { Skeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import { useDataset } from '../../api/useDataset'
import { useFilterStore, useFilters } from '../../state/filterStore'
import type { EmployeeProfile } from '../../api/types'
import { formatPercent } from '../../lib/formatters'

export function EmployeeDrilldown() {
  const filters = useFilters()
  const department = useFilterStore((s) => s.department)
  const taskCategory = useFilterStore((s) => s.task_category)
  const { data: dataset } = useDataset()

  const eligibleEmployeeIds = useMemo(() => {
    if (!dataset) return null
    if (!taskCategory) return null
    const ids = new Set<string>()
    for (const row of dataset.activity) {
      if (row.is_duplicate || !row.employee_id) continue
      if (row.task_category === taskCategory) ids.add(row.employee_id)
    }
    return ids
  }, [dataset, taskCategory])

  const employeeOptions = useMemo(() => {
    if (!dataset) return []
    return dataset.employees
      .filter((e) => e.has_activity)
      .filter((e) => !department || e.department === department)
      .filter((e) => !eligibleEmployeeIds || eligibleEmployeeIds.has(e.employee_id))
      .sort((a, b) => a.employee_id.localeCompare(b.employee_id))
  }, [dataset, department, eligibleEmployeeIds])

  const [selected, setSelected] = useState<string | null>(null)

  useEffect(() => {
    if (employeeOptions.length === 0) {
      setSelected(null)
      return
    }
    if (!selected || !employeeOptions.some((e) => e.employee_id === selected)) {
      setSelected(employeeOptions[0].employee_id)
    }
  }, [employeeOptions, selected])

  const { data: profile, isLoading } = useAggregate<EmployeeProfile>(
    'employeeProfile',
    filters,
    { employeeId: selected },
    { enabled: !!selected },
  )

  return (
    <Card title="Employee drill-down" id="employee-drilldown">
      {taskCategory && (
        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          Showing employees who logged "{taskCategory}" ({employeeOptions.length})
        </p>
      )}

      {employeeOptions.length === 0 && dataset && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>No employees match the current filters.</p>
      )}

      {employeeOptions.length > 0 && (
        <select
          value={selected ?? ''}
          onChange={(e) => setSelected(e.target.value)}
          style={{
            alignSelf: 'flex-start',
            fontSize: '0.8125rem',
            padding: '6px 10px',
            borderRadius: 'var(--radius-sm)',
            border: '1px solid var(--gridline)',
            background: 'var(--surface-2)',
            color: 'var(--text-primary)',
          }}
        >
          {employeeOptions.map((e) => (
            <option key={e.employee_id} value={e.employee_id}>
              {e.employee_id} — {e.role ?? 'no HRMS role'} {e.has_hrms_record ? '' : '(no HRMS record)'}
            </option>
          ))}
        </select>
      )}

      {isLoading && <Skeleton height={160} />}

      {profile && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1rem', marginTop: 4 }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>
              <strong style={{ color: 'var(--text-primary)' }}>{profile.department ?? 'Unknown dept.'}</strong>
              {' · '}
              {profile.role ?? 'no HRMS role on file'}
              {!profile.has_hrms_record && (
                <span style={{ color: 'var(--status-warning)' }}> · no HRMS compensation record</span>
              )}
            </div>
            <div style={{ display: 'flex', gap: '1.5rem' }}>
              <div>
                <div className="tabular" style={{ fontSize: '1.25rem', fontWeight: 600 }}>
                  {(profile.total_minutes_logged / 60).toFixed(1)}h
                </div>
                <div style={{ fontSize: '0.6875rem', color: 'var(--text-muted)' }}>total logged</div>
              </div>
              <div>
                <div className="tabular" style={{ fontSize: '1.25rem', fontWeight: 600 }}>
                  {formatPercent(profile.repetitive_share)}
                </div>
                <div style={{ fontSize: '0.6875rem', color: 'var(--text-muted)' }}>repetitive share</div>
              </div>
            </div>

            {profile.peer_comparison.peer_count > 0 ? (
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                vs. {profile.peer_comparison.peer_count} peer(s) in the same role: avg{' '}
                {((profile.peer_comparison.peer_avg_total_minutes ?? 0) / 60).toFixed(1)}h logged,{' '}
                {formatPercent(profile.peer_comparison.peer_avg_repetitive_share)} repetitive
              </p>
            ) : (
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>No peers on file in the same role.</p>
            )}
          </div>

          <div>
            <div style={{ fontSize: '0.6875rem', color: 'var(--text-muted)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.03em' }}>
              Top tasks
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {profile.top_tasks.map((t) => {
                const share = t.minutes > 0 ? t.repetitive_minutes / t.minutes : 0
                return (
                  <div key={t.task_category} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span style={{ fontSize: '0.75rem', flex: 1, color: 'var(--text-secondary)' }}>{t.task_category}</span>
                    <div style={{ width: 60, height: 6, borderRadius: 3, background: 'var(--gridline)', overflow: 'hidden' }}>
                      <div style={{ width: `${share * 100}%`, height: '100%', background: 'var(--series-5)' }} />
                    </div>
                    <span className="tabular" style={{ fontSize: '0.75rem', width: 36, textAlign: 'right', color: 'var(--text-muted)' }}>
                      {Math.round(t.minutes)}m
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}
    </Card>
  )
}