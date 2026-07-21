import type { CSSProperties, ReactNode } from 'react'

export function Card({
  title,
  action,
  children,
  style,
  id,
}: {
  title?: ReactNode
  action?: ReactNode
  children: ReactNode
  style?: CSSProperties
  id?: string
}) {
  return (
    <section
      id={id}
      style={{
        background: 'var(--surface-1)',
        border: `1px solid var(--border)`,
        borderRadius: 'var(--radius-lg)',
        boxShadow: 'var(--shadow-card)',
        padding: '1.25rem',
        display: 'flex',
        flexDirection: 'column',
        gap: '0.75rem',
        minWidth: 0,
        ...style,
      }}
    >
      {(title || action) && (
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
          {title && (
            <h3 style={{ fontSize: '0.9375rem', fontWeight: 600, color: 'var(--text-primary)' }}>{title}</h3>
          )}
          {action}
        </div>
      )}
      {children}
    </section>
  )
}