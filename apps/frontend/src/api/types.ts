export interface ActivityRow {
  row_id: number
  employee_id: string | null
  employee_id_raw: string
  is_unattributed: boolean
  department: string
  timestamp: string | null
  date: string | null
  week: number | null
  app_used: string
  app_used_raw: string
  app_unmapped: boolean
  task_category: string
  task_category_raw: string
  task_unmapped: boolean
  duration_minutes: number | null
  duration_minutes_raw: string
  duration_valid: boolean
  duration_flag: string | null
  is_repetitive: boolean | null
  is_repetitive_raw: string
  is_duplicate: boolean
}

export interface NormalizedEmployee {
  employee_id: string
  name: string | null
  department: string | null
  role: string | null
  tenure_months: number | null
  working_hours_start: string | null
  working_hours_end: string | null
  hours_per_day: number | null
  hours_per_day_source: string | null
  comp_annual_inr: number | null
  comp_source: string | null
  monthly_inr: number | null
  inr_per_minute: number | null
  status: string
  terminated_on: string | null
  schema_variant: string
  has_hrms_record: boolean
  has_activity: boolean
}

export interface ResolvedConflict {
  employee_id: string
  kept_schema_variant: string
  kept_role: string | null
  dropped_variants: string[]
  dropped_roles: (string | null)[]
  reason: string
}

export interface QualityReport {
  activity: {
    total_rows_ingested: number
    duplicate_rows_dropped: number
    unattributed_employee_rows: number
    timestamp_unparseable_rows: number
    app_unmapped_rows: number
    task_unmapped_rows: number
    is_repetitive_unknown_rows: number
    duration_flagged: {
      blank: number
      negative: number
      zero: number
      outlier: number
      unparseable: number
      total: number
    }
    rows_usable_for_employee_level_analysis: number
  }
  employees: {
    unique_employees_after_dedup: number
    total_employees_in_normalized_dataset: number
    resolved_duplicate_conflicts: ResolvedConflict[]
    employees_missing_from_hrms: string[]
    employees_with_no_activity: string[]
  }
}

export interface DatasetResponse {
  activity: ActivityRow[]
  employees: NormalizedEmployee[]
  quality_report: QualityReport
}

export interface Filters {
  department?: string | null
  task_category?: string | null
  app_used?: string | null
  employee_id?: string | null
  week?: number | null
}

export interface HeadlineNumbers {
  hours_per_month: number
  inr_per_month: number
  methodology: {
    observed_period_days: number
    scale_factor_to_30_day_month: number
    formula: string
    excluded_employees_no_compensation_record: string[]
    note: string
  }
}

export interface BreakdownRow {
  group: string
  total_minutes: number
  row_count: number
  distinct_employees: number
  repetitive_minutes: number
  repetitive_share: number
  total_inr: number
  total_hours: number
}

export interface BreakdownResponse {
  by: 'task' | 'app' | 'department'
  rows: BreakdownRow[]
}

export interface RankingRow {
  task_category: string
  volume_minutes: number
  row_count: number
  distinct_employees: number
  repetitiveness: number
  rupee_impact: number
  concentration: number
  volume_norm: number
  rupee_norm: number
  concentration_norm: number
  score: number
}

export interface RankingResponse {
  ranking: RankingRow[]
  methodology: {
    formula: string
    weights: Record<string, number>
    rationale: string
  }
}

export interface EmployeeProfile {
  employee_id: string
  name: string | null
  department: string | null
  role: string | null
  has_hrms_record: boolean
  total_minutes_logged: number
  repetitive_share: number | null
  top_tasks: Array<{ task_category: string; minutes: number; repetitive_minutes: number }>
  peer_comparison: {
    role: string | null
    peer_count: number
    peer_avg_total_minutes: number | null
    peer_avg_repetitive_share: number | null
  }
}

export interface WowTrendPoint {
  week: number
  repetitive_share?: number
  task_category?: string
  duration_minutes?: number
}

export interface WowTrendResponse {
  dimension: string
  series: WowTrendPoint[]
  top_categories?: string[]
}

export interface Anomaly {
  type: string
  title: string
  justification: string
  row_count?: number
  employee_ids?: string[]
  departments?: string[]
  week?: number
  repetitive_share?: number
  department_mean_repetitive_share?: number
  z_score?: number
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ToolCallRecord {
  name: string
  args: Record<string, unknown>
  result: unknown
}

export interface ChatResponse {
  reply: string
  tool_calls: ToolCallRecord[]
}