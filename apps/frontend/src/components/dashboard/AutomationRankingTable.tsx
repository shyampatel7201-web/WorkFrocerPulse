import { useState } from 'react'

import { Card } from '../layout/Card'
import { Skeleton } from '../layout/Skeleton'
import { useAggregate } from '../../api/useAggregate'
import { useFilters } from '../../state/filterStore'
import type { RankingResponse } from '../../api/types'
import { formatInr, formatPercent } from '../../lib/formatters'

function ScoreMeter({ score }: { score: number }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, minWidth: 96 }}>
      <div style={{ flex: 1, height: 6, borderRadius: 3, background: 'color-mix(in srgb, var(--series-1) 18%, var(--surface-2))' }}>
        <div
          style={{
            height: '100%',
            width: `${Math.round(score * 100)}%`,
            borderRadius: 3,
            background: 'var(--series-1)',
          }}
        />
      </div>
      <span className="tabular" style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', width: 32, textAlign: 'right' }}>
        {(score * 100).toFixed(0)}
      </span>
    </div>
  )
}

export function AutomationRankingTable() {
  const filters = useFilters()
  const { data, isLoading, isError, error } = useAggregate<RankingResponse>('ranking', filters, { topN: 8 })
  const [showMethodology, setShowMethodology] = useState(false)

  return (
    <Card
      title="Automation-priority ranking"
      action={
        <button
          onClick={() => setShowMethodology((v) => !v)}
          style={{ fontSize: '0.75rem', color: 'var(--series-1)', background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
        >
          {showMethodology ? 'hide formula' : 'show formula'}
        </button>
      }
    >
      {showMethodology && data && (
        <div
          style={{
            fontSize: '0.8125rem',
            color: 'var(--text-secondary)',
            background: 'var(--surface-2)',
            border: '1px solid var(--gridline)',
            borderRadius: 'var(--radius-sm)',
            padding: '0.75rem',
            lineHeight: 1.5,
          }}
        >
          <code style={{ display: 'block', marginBottom: 6, fontSize: '0.75rem' }}>{data.methodology.formula}</code>
          {data.methodology.rationale}
        </div>
      )}

      {isLoading && <Skeleton height={260} />}
      {isError && <p style={{ color: 'var(--status-critical)', fontSize: '0.8125rem' }}>Couldn't load: {(error as Error).message}</p>}

      {data && data.ranking.length === 0 && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', padding: '1rem 0' }}>
          No task categories match the current filters.
        </p>
      )}

      {data && data.ranking.length > 0 && (
        <div className="scroll-x">
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8125rem' }}>
            <thead>
              <tr style={{ textAlign: 'left', color: 'var(--text-muted)', fontSize: '0.6875rem', textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                <th style={{ padding: '4px 8px 8px 0' }}>Task category</th>
                <th style={{ padding: '4px 8px' }}>Score</th>
                <th style={{ padding: '4px 8px' }}>Repetitive</th>
                <th style={{ padding: '4px 8px' }}>₹ impact</th>
                <th style={{ padding: '4px 8px' }}>Employees</th>
              </tr>
            </thead>
            <tbody>
              {data.ranking.map((row, i) => (
                <tr key={row.task_category} style={{ borderTop: '1px solid var(--gridline)' }}>
                  <td style={{ padding: '8px 8px 8px 0', fontWeight: 500 }}>
                    <span className="tabular" style={{ color: 'var(--text-muted)', marginRight: 6 }}>
                      {i + 1}
                    </span>
                    {row.task_category}
                  </td>
                  <td style={{ padding: '8px' }}>
                    <ScoreMeter score={row.score} />
                  </td>
                  <td className="tabular" style={{ padding: '8px' }}>{formatPercent(row.repetitiveness)}</td>
                  <td className="tabular" style={{ padding: '8px' }}>{formatInr(row.rupee_impact)}</td>
                  <td className="tabular" style={{ padding: '8px' }}>{row.distinct_employees}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  )
}