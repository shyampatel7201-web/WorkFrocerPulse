import { AnomalyCallout } from './components/dashboard/AnomalyCallout'
import { AutomationRankingTable } from './components/dashboard/AutomationRankingTable'
import { BreakdownChart } from './components/dashboard/BreakdownChart'
import { DataQualityPanel } from './components/dashboard/DataQualityPanel'
import { EmployeeDrilldown } from './components/dashboard/EmployeeDrilldown'
import { HeadlineNumbers } from './components/dashboard/HeadlineNumbers'
import { WowTrendChart } from './components/dashboard/WowTrendChart'
import { ExecutiveSummaryLayout } from './components/export/ExecutiveSummaryLayout'
import { ExportButton } from './components/export/ExportButton'
import { ErrorBoundary } from './components/layout/ErrorBoundary'
import { FilterBar } from './components/layout/FilterBar'
import { ChatPanel } from './components/assistant/ChatPanel'
import { useDataset } from './api/useDataset'

function Section({ label, children }: { label: string; children: React.ReactNode }) {
  return <ErrorBoundary fallbackLabel={label}>{children}</ErrorBoundary>
}

function App() {
  const { isLoading, isError, error } = useDataset()

  return (
    <div style={{ minHeight: '100%', paddingBottom: '3rem' }}>
      <header
        style={{
          position: 'sticky',
          top: 0,
          zIndex: 10,
          background: 'color-mix(in srgb, var(--surface-0) 92%, transparent)',
          backdropFilter: 'blur(8px)',
          borderBottom: '1px solid var(--gridline)',
          padding: '0.875rem 1.5rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
          flexWrap: 'wrap',
        }}
      >
        <div>
          <h1 style={{ fontSize: '1.125rem', fontWeight: 700 }}>Workforce Pulse</h1>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Where the company is losing time and money, and what to automate first.
          </p>
        </div>
        <ExportButton />
      </header>

      <main style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem', maxWidth: 1280, margin: '0 auto' }}>
        {isLoading && <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>Loading dataset…</p>}
        {isError && (
          <p style={{ color: 'var(--status-critical)', fontSize: '0.875rem' }}>
            Couldn't load the dataset: {(error as Error).message}
          </p>
        )}

        <Section label="Filters">
          <FilterBar />
        </Section>

        <Section label="Data quality panel">
          <DataQualityPanelGate />
        </Section>

        <Section label="Headline numbers">
          <HeadlineNumbers />
        </Section>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '1.25rem' }}>
          <Section label="Time-sink breakdown">
            <BreakdownChart />
          </Section>
          <Section label="Automation ranking">
            <AutomationRankingTable />
          </Section>
        </div>

        <Section label="Employee drill-down">
          <EmployeeDrilldown />
        </Section>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
          <Section label="Week-over-week trend">
            <WowTrendChart />
          </Section>
          <Section label="Anomalies">
            <AnomalyCallout />
          </Section>
        </div>

        <Section label="AI assistant">
          <ChatPanel />
        </Section>
      </main>

      <Section label="Executive summary export">
        <ExecutiveSummaryLayout />
      </Section>
    </div>
  )
}

function DataQualityPanelGate() {
  const { data } = useDataset()
  if (!data) return null
  return <DataQualityPanel report={data.quality_report} />
}

export default App