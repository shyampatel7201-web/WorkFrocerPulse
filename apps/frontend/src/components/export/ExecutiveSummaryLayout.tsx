import { useAggregate } from '../../api/useAggregate'
import { useDataset } from '../../api/useDataset'
import { useFilterStore, useFilters } from '../../state/filterStore'
import type { HeadlineNumbers, RankingResponse } from '../../api/types'
import { formatInrFull, formatPercent } from '../../lib/formatters'

const PAGE_WIDTH = 960

export function ExecutiveSummaryLayout() {
  const filters = useFilters()
  const department = useFilterStore((s) => s.department)
  const taskCategory = useFilterStore((s) => s.task_category)
  const { data: dataset } = useDataset()
  const { data: headline } = useAggregate<HeadlineNumbers>('headline', filters)
  const { data: ranking } = useAggregate<RankingResponse>('ranking', filters, { topN: 5 })

  const dates = dataset?.activity
    .map((r) => r.date)
    .filter((d): d is string => !!d)
    .sort()
  const dateRange = dates && dates.length > 0 ? `${dates[0]} to ${dates[dates.length - 1]}` : '—'

  const scopeLine = [department && `Department: ${department}`, taskCategory && `Task category: ${taskCategory}`]
    .filter(Boolean)
    .join(' · ')

  return (
    // Wrapper is pinned at (0,0) with zero size and clipped via overflow —
    // NOT pushed thousands of pixels off-screen. html-to-image renders the
    // target node's own subtree independent of page position, but an
    // extreme negative offset (e.g. left: -10000px) has been observed to
    // produce a blank/garbled capture in Chromium; keeping the real element
    // at normal coordinates and hiding it through an ancestor's
    // `overflow: hidden` avoids that without making it visible to the user.
    <div style={{ position: 'fixed', top: 0, left: 0, width: 0, height: 0, overflow: 'hidden', pointerEvents: 'none' }}>
    <div
      id="executive-summary"
      style={{
        width: PAGE_WIDTH,
        background: '#ffffff',
        color: '#0b0b0b',
        fontFamily: 'system-ui, -apple-system, "Segoe UI", sans-serif',
        padding: '48px 56px',
        display: 'flex',
        flexDirection: 'column',
        gap: 28,
      }}
    >
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '2px solid #0b0b0b', paddingBottom: 16 }}>
        <div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>Workforce Pulse — Executive Summary</div>
          <div style={{ fontSize: 13, color: '#52514e', marginTop: 4 }}>
            Activity logged {dateRange} {scopeLine ? `· Scope: ${scopeLine}` : '· All departments'}
          </div>
        </div>
      </header>

      <section style={{ display: 'flex', gap: 32 }}>
        <StatBlock label="Recoverable time / month" value={headline ? `${headline.hours_per_month.toLocaleString('en-IN')} hrs` : '—'} />
        <StatBlock label="Recoverable cost / month" value={headline ? formatInrFull(headline.inr_per_month) : '—'} />
      </section>

      <section>
        <div style={{ fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.04em', color: '#52514e', marginBottom: 10 }}>
          Top 5 automation opportunities
        </div>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
          <thead>
            <tr style={{ textAlign: 'left', borderBottom: '1px solid #0b0b0b' }}>
              <th style={{ padding: '6px 8px 6px 0' }}>#</th>
              <th style={{ padding: '6px 8px' }}>Task category</th>
              <th style={{ padding: '6px 8px' }}>Score</th>
              <th style={{ padding: '6px 8px' }}>Repetitive</th>
              <th style={{ padding: '6px 8px' }}>₹ impact / mo</th>
            </tr>
          </thead>
          <tbody>
            {ranking?.ranking.map((row, i) => (
              <tr key={row.task_category} style={{ borderBottom: '1px solid #e1e0d9' }}>
                <td style={{ padding: '6px 8px 6px 0' }}>{i + 1}</td>
                <td style={{ padding: '6px 8px', fontWeight: 600 }}>{row.task_category}</td>
                <td style={{ padding: '6px 8px' }}>{(row.score * 100).toFixed(0)}</td>
                <td style={{ padding: '6px 8px' }}>{formatPercent(row.repetitiveness)}</td>
                <td style={{ padding: '6px 8px' }}>{formatInrFull(row.rupee_impact)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <footer style={{ marginTop: 12, fontSize: 11, color: '#898781', borderTop: '1px solid #e1e0d9', paddingTop: 12 }}>
        Generated from the live Workforce Pulse dashboard on {new Date().toISOString().slice(0, 10)}. Methodology for the
        headline numbers and ranking formula is documented in the project README and in-app methodology drawers.
      </footer>
    </div>
    </div>
  )
}

function StatBlock({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div style={{ fontSize: 28, fontWeight: 700 }}>{value}</div>
      <div style={{ fontSize: 12, color: '#52514e', marginTop: 2 }}>{label}</div>
    </div>
  )
}