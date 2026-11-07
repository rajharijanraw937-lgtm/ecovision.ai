export interface CategoryGuide {
  material_type?: string
  is_recyclable?: boolean
  items_included?: string[]
  can_recycle?: string[]
  cannot_recycle?: string[]
  preparation_steps?: string[]
  what_to_avoid?: string[]
  common_mistakes?: string[]
  disposal_locations?: string[]
  recycled_products?: string[]
  where_to_recycle?: string
  environmental_benefits?: string
  region_notes?: { general?: string; IN?: string; AU?: string }
  sources?: string[]
}

export interface Category {
  id: number
  name: string
  display_name: string
  description: string
  color_code: string
  icon: string
  is_recyclable: boolean
  guide: CategoryGuide | null
}

export interface QuizQuestion {
  id: number
  question: string
  options: string[]
  correct_index: number
  explanation: string
  category: string
  difficulty: 'easy' | 'medium' | 'hard'
}

export const QUIZ_CATEGORIES = ['plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'e_waste', 'trash', 'general']

export interface ModelVersion {
  id: number
  version: string
  accuracy: number | null
  dataset_name: string
  dataset_size: number
  training_epochs: number
  architecture: string
  is_active: boolean
  created_at: string
  model_path: string
  file_exists: boolean
  metadata: { categories?: string[]; num_classes?: number; test_accuracy?: number; test_size?: number; dataset_name?: string } | null
  evaluation: { test_accuracy?: number; per_class?: Record<string, number> } | null
  latest_evaluation: EvaluationRun | null
  calibration: { confidence_threshold?: number; margin_threshold?: number; coverage?: number; accuracy_when_confident?: number; ood_rejection?: number } | null
}

export interface ClassMetric { precision: number; recall: number; f1: number; support: number }
export interface EvaluationRun {
  evaluated_at: string; test_size: number; accuracy: number; macro_precision: number | null; macro_recall: number | null; macro_f1: number | null
  report: { classes?: string[]; confusion_matrix?: number[][]; per_class_metrics?: Record<string, ClassMetric>; weighted_avg?: { precision: number; recall: number; f1: number }; method?: string; batch_ms_per_image_cpu?: number }
}

export interface ModelData {
  versions: ModelVersion[]
  thresholds: { confidence: number; margin: number; source?: string }
  loaded_classes: string[]
}
