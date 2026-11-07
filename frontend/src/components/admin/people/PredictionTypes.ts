export interface TopPrediction {
  category: string
  confidence: number
}

export interface AdminPrediction {
  id: number
  user_id: number
  user_email: string
  predicted_category: string
  confidence: number
  is_confident: boolean
  source: string
  created_at: string
  top_predictions: TopPrediction[]
  has_image: boolean
  correction: string | null
}

export const CATEGORIES = ['plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash', 'uncertain']
