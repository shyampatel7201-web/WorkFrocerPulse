import { useQuery } from '@tanstack/react-query'

import { getDataset } from './client'

export function useDataset() {
  return useQuery({
    queryKey: ['dataset'],
    queryFn: getDataset,
    staleTime: Infinity, // the source data is static for the lifetime of the deployed backend
  })
}