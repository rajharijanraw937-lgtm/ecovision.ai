export interface SeriesPoint { period: string; predictions: number; uncertain: number; signups: number; recycled_kg: number }
export interface Totals { predictions: number; uncertain: number; signups: number; recycled_kg: number; uncertain_rate: number }
export interface CategoryCount { category: string; count: number }
export interface SourceCount { source: string; count: number }
export interface ImpactMaterial { material: string; weight_kg: number; co2e_kg: number | null; energy_kwh: number | null; water_l: number | null; factor_source: string | null; excluded: boolean }
export interface Impact { materials: ImpactMaterial[]; total_kg: number; co2e_kg: number; excluded_materials: string[]; methodology: string }
export interface ModelEvaluation { version: string; accuracy: number | null; macro_precision: number | null; macro_recall: number | null; macro_f1: number | null; test_size: number | null; evaluated_at: string | null; source: string }

export interface AnalyticsData {
  range: { from: string; to: string }
  granularity: 'day' | 'week' | 'month'
  series: SeriesPoint[]
  totals: Totals
  top_categories: CategoryCount[]
  sources: SourceCount[]
  active_users: number
  impact: Impact
  model_evaluation: ModelEvaluation | null
}

export type Granularity = 'day' | 'week' | 'month'
export interface RangeParams { from: string; to: string; granularity: Granularity }
