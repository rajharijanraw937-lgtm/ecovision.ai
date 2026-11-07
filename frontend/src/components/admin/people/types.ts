export interface UserProfile {
  full_name: string | null
  phone: string | null
  city: string | null
  avatar_url: string | null
}

export interface UserStats {
  predictions: number
  posts: number
  points: number
  last_prediction: string | null
}

export interface AdminUser {
  id: number
  email: string
  role: 'user' | 'admin'
  is_active: boolean
  created_at: string
  profile: UserProfile | null
  stats: UserStats
}

export interface RecentPrediction {
  id: number
  predicted_category: string
  confidence: number
  is_confident: boolean
  source: string
  created_at: string
}

export interface AdminUserDetail extends AdminUser {
  recent_predictions: RecentPrediction[]
}
