export interface User {
  id: number
  email: string
  role: 'user' | 'admin'
  is_active: boolean
  created_at: string
  profile: { full_name: string; phone: string; city: string; avatar_url?: string } | null
}

export interface Prediction {
  id: number
  image_filename: string
  predicted_category: string
  confidence: number
  top_predictions: { category: string; confidence: number }[]
  is_confident: boolean
  source: 'upload' | 'camera'
  weight_kg: number
  created_at: string
  recycling_tip?: string
}

export interface WasteCategory {
  id: number
  name: string
  display_name: string
  description: string
  color_code: string
  icon: string
  is_recyclable: boolean
}

export interface RecyclingCentre {
  id: number
  name: string
  address: string
  city: string
  latitude: number
  longitude: number
  phone?: string
  website?: string
  opening_hours?: Record<string, string>
  is_verified: boolean
  data_source?: string
  last_updated?: string
  materials: { id: number; material_name: string }[]
  distance_km?: number
}

export interface ApiResponse<T = unknown> {
  success: boolean
  message: string
  data?: T
}

export interface PaginatedData<T> {
  items: T[]
  total: number
  pages: number
  current_page: number
  per_page: number
  has_next: boolean
  has_prev: boolean
}
