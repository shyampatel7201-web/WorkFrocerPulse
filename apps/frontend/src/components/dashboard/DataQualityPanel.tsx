import { useState } from 'react'

import { Card } from '../layout/Card'
import type { QualityReport } from '../../api/types'

function Stat({ label, value, tone }: { label: string; value: number | string; tone?: 'muted' | 'warning' }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 2, minWidth: 96 }}>
      <span className="tabular" style={{ fontSize: '1.375rem', fontWeight: 600, color: tone === 'warning' ? 'var(--status-warning)' : 'var(--text-primary)' }}>
        {value}
      </span>
      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{label}</span>
    </div>
  )
}

export function DataQualityPanel({ report }: { report: QualityReport }) {
  const [expanded, setExpanded] = useState(false)
  const a = report.activity
  const e = report.employees

  return (
    <Card
      title="Data quality"
      action={
        <button
          onClick={() => setExpanded((v) => !v)}
          style={{
            fontSize: '0.8125rem',
            color: 'var(--series-1)',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            padding: 0,
          }}
        >
          {expanded ? 'Hide detail' : 'Show detail'}
        </button>
      }
    >
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1.5rem' }}>
        <Stat label="rows ingested" value={a.total_rows_ingested} />
        <Stat label="duplicates dropped" value={a.duplicate_rows_dropped} tone={a.duplicate_rows_dropped ? 'warning' : undefined} />
        <Stat label="duration flagged" value={a.duration_flagged.total} tone={a.duration_flagged.total ? 'warning' : undefined} />
        <Stat label="unattributed rows" value={a.unattributed_employee_rows} tone={a.unattributed_employee_rows ? 'warning' : undefined} />
        <Stat label="app spellings unified" value={`${a.app_unmapped_rows} unmapped`} />
        <Stat label="task spellings unified" value={`${a.task_unmapped_rows} unmapped`} />
        <Stat label="employees missing HRMS" value={e.employees_missing_from_hrms.length} tone={e.employees_missing_from_hrms.length ? 'warning' : undefined} />
        <Stat label="HRMS records with no activity" value={e.employees_with_no_activity.length} tone={e.employees_with_no_activity.length ? 'warning' : undefined} />
      </div>

      {expanded && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', paddingTop: '0.5rem', borderTop: '1px solid var(--gridline)' }}>
          <DetailRow label="Duration issues">
            {a.duration_flagged.blank} blank · {a.duration_flagged.negative} negative · {a.duration_flagged.zero} zero ·{' '}
            {a.duration_flagged.outlier} outlier (&gt;180 min, incl. the 999-minute sentinel rows) — all excluded from time/₹
            sums, kept in row counts.
          </DetailRow>
          <DetailRow label="Unknown employee_id rows">
            {a.unattributed_employee_rows} row(s) logged employee_id "?" — department is known so they still count in
            department/task rollups, but are excluded from any per-employee or ₹ figure.
          </DetailRow>
          {e.resolved_duplicate_conflicts.map((c) => (
            <DetailRow key={c.employee_id} label={`${c.employee_id} — duplicate HRMS record`}>
              Kept the {c.kept_schema_variant.replace('_', ' ')} record ("{c.kept_role}"); dropped{' '}
              {c.dropped_roles.filter(Boolean).join(', ')}. {c.reason}.
            </DetailRow>
          ))}
          {e.employees_missing_from_hrms.length > 0 && (
            <DetailRow label="Missing from HRMS">
              {e.employees_missing_from_hrms.join(', ')} — has activity-log rows but no HRMS record. Included in hours-based
              analysis, excluded from ₹ figures (no compensation to attribute).
            </DetailRow>
          )}
          {e.employees_with_no_activity.length > 0 && (
            <DetailRow label="No logged activity">
              {e.employees_with_no_activity.join(', ')} — has an HRMS record but never appears in the activity log. Excluded
              from time-sink dashboards.
            </DetailRow>
          )}
        </div>
      )}
    </Card>
  )
}

function DetailRow({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
      <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{label}: </span>
      {children}
    </div>
  )
}