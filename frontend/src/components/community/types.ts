export interface Post {
  id: number; author: string; type: 'tip' | 'achievement' | 'general'; title: string; body: string
  city: string | null; status: string; like_count: number; comment_count: number
  liked_by_me: boolean; is_mine: boolean; created_at: string
}
export interface Comment { id: number; author: string; body: string; is_mine: boolean; created_at: string }
export interface CommunityChallenge {
  id: number; title: string; description: string; target_category: string | null; target_count: number
  start_date: string; end_date: string; participant_count: number; progress: number; joined: boolean
}
export interface CleanupEvent {
  id: number; title: string; description: string; city: string; address: string; start_at: string; end_at: string
  max_participants: number | null; rsvp_count: number; is_full: boolean; status: string; is_mine: boolean; rsvped_by_me: boolean
}

export const errMsg = (e: unknown, fallback: string) =>
  (e as { response?: { data?: { message?: string } } })?.response?.data?.message || fallback

export const REPORT_REASONS = ['spam', 'offensive', 'misinformation', 'other'] as const
