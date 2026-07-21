export function Skeleton({ height = 20, width = '100%' }: { height?: number | string; width?: number | string }) {
  return (
    <div
      style={{
        height,
        width,
        borderRadius: 'var(--radius-sm)',
        background:
          'linear-gradient(90deg, var(--gridline) 25%, var(--surface-2) 37%, var(--gridline) 63%)',
        backgroundSize: '400% 100%',
        animation: 'skeleton-shimmer 1.4s ease infinite',
      }}
    />
  )
}

export function CardSkeleton() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <Skeleton height={14} width="40%" />
      <Skeleton height={32} width="60%" />
      <Skeleton height={14} width="80%" />
    </div>
  )
}