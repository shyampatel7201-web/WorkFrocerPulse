import { useDataset } from '../../api/useDataset'
import { useFilterStore } from '../../state/filterStore'

export function FilterBar() {
  const { data } = useDataset()
  const department = useFilterStore((s) => s.department)
  const taskCategory = useFilterStore((s) => s.task_category)
  const setDepartment = useFilterStore((s) => s.setDepartment)
  const setTaskCategory = useFilterStore((s) => s.setTaskCategory)
  const clearAll = useFilterStore((s) => s.clearAll)

  const departments = data
    ? Array.from(new Set(data.employees.map((e) => e.department).filter(Boolean) as string[])).sort()
    : []

  const hasActiveFilters = !!department || !!taskCategory

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
      {departments.map((dept) => (
        <button
          key={dept}
          onClick={() => setDepartment(dept)}
          style={{
            fontSize: '0.8125rem',
            padding: '6px 12px',
            borderRadius: 999,
            border: '1px solid var(--gridline)',
            background: department === dept ? 'var(--series-1)' : 'var(--surface-1)',
            color: department === dept ? '#fff' : 'var(--text-secondary)',
            cursor: 'pointer',
            transition: 'background 0.12s ease',
          }}
        >
          {dept}
        </button>
      ))}

      {taskCategory && (
        <span
          style={{
            fontSize: '0.8125rem',
            padding: '6px 12px',
            borderRadius: 999,
            background: 'var(--series-6)',
            color: '#fff',
            display: 'flex',
            alignItems: 'center',
            gap: 6,
          }}
        >
          Task: {taskCategory}
          <button
            onClick={() => setTaskCategory(taskCategory)}
            aria-label="Clear task category filter"
            style={{ background: 'none', border: 'none', color: '#fff', cursor: 'pointer', fontSize: '0.875rem', lineHeight: 1, padding: 0 }}
          >
            ×
          </button>
        </span>
      )}

      {hasActiveFilters && (
        <button
          onClick={clearAll}
          style={{
            fontSize: '0.75rem',
            color: 'var(--text-muted)',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            textDecoration: 'underline',
          }}
        >
          Clear filters
        </button>
      )}
    </div>
  )
}