export interface Confusion { predicted: string; actual: string; count: number }

export interface FeedbackItem {
  id: number
  prediction_id: number
  user_id: number
  user_email: string | null
  predicted_category: string | null
  confidence: number | null
  correct_category: string
  note: string | null
  status: 'new' | 'approved' | 'rejected'
  review_note: string | null
  reviewer_email: string | null
  reviewed_at: string | null
  in_dataset: boolean
  created_at: string
}

export interface DatasetSummary { counts: Record<string, number>; total: number; note: string }
