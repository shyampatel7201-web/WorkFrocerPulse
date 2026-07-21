import { useMemo } from 'react'
import { create } from 'zustand'

import type { Filters } from '../api/types'

interface FilterState extends Filters {
  setDepartment: (department: string | null) => void
  setTaskCategory: (taskCategory: string | null) => void
  setWeek: (week: number | null) => void
  clearAll: () => void
}

export const useFilterStore = create<FilterState>((set) => ({
  department: null,
  task_category: null,
  app_used: null,
  employee_id: null,
  week: null,

  setDepartment: (department) =>
    set((state) => ({ department: state.department === department ? null : department })),
  setTaskCategory: (taskCategory) =>
    set((state) => ({ task_category: state.task_category === taskCategory ? null : taskCategory })),
  setWeek: (week) => set((state) => ({ week: state.week === week ? null : week })),
  clearAll: () => set({ department: null, task_category: null, app_used: null, employee_id: null, week: null }),
}))

// Selecting each primitive field separately (rather than a selector that
// builds+returns a new object literal every call) keeps each subscription
// referentially stable across renders — Zustand's useSyncExternalStore
// treats a fresh object identity as a changed snapshot every time, which
// causes an infinite re-render loop. useMemo only rebuilds the Filters
// object when one of the primitives actually changes.
export function useFilters(): Filters {
  const department = useFilterStore((s) => s.department)
  const task_category = useFilterStore((s) => s.task_category)
  const app_used = useFilterStore((s) => s.app_used)
  const employee_id = useFilterStore((s) => s.employee_id)
  const week = useFilterStore((s) => s.week)

  return useMemo(
    () => ({ department, task_category, app_used, employee_id, week }),
    [department, task_category, app_used, employee_id, week],
  )
}