/* Shared admin activity-log type (rendered by home/ActivityHealthActions and LogRow). */
export interface ActivityItem {
  id: number
  user_id: number | null
  action: string
  resource_type: string | null
  resource_id: number | null
  details: string | null
  created_at: string
}
