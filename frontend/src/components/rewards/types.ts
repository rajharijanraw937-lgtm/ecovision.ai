export interface Badge { code: string; name: string; description: string; icon: string; earned_at: string }
export interface NextBadge { code: string; name: string; progress: number; target: number }
export interface LedgerEntry { id: number; points: number; reason_code: string; reference_type: string | null; created_at: string }
export interface Summary {
  points: number; points_30d: number; streak_days: number; best_streak: number
  badges: Badge[]; next_badges: NextBadge[]; recent: LedgerEntry[]
}
export interface Challenge { title: string; progress: number; target: number; bonus: number; completed: boolean }
export interface Challenges { daily: Challenge; weekly: Challenge }
export interface LeaderEntry { rank: number; display_name: string; points: number }

export const REASONS: Record<string, string> = {
  detection: 'Confident AI detection',
  detection_low_confidence: 'Low-confidence detection (no points)',
  duplicate: 'Duplicate image (no points)',
  detection_duplicate: 'Duplicate image (no points)',
  detection_capped: 'Daily cap reached (no points)',
  challenge: 'Challenge bonus',
  quiz: 'Recycling quiz',
}
