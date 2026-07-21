import { useQuery } from '@tanstack/react-query'

import { postAggregate } from './client'
import type { Filters } from './types'

export function useAggregate<T>(
  type: 'headline' | 'breakdown' | 'ranking' | 'employeeProfile' | 'wowTrend' | 'anomaly',
  filters: Filters,
  params: Record<string, unknown> = {},
  options: { enabled?: boolean } = {},
) {
  return useQuery({
    queryKey: ['aggregate', type, filters, params],
    queryFn: () => postAggregate<T>({ type, filters, params }),
    enabled: options.enabled ?? true,
  })
}