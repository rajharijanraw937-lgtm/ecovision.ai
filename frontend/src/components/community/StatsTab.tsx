import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import api from '../../services/api'
import LoadingSpinner from '../shared/LoadingSpinner'

interface Stats { total_members: number; total_detections: number; last_30_days_detections: number; posts_count: number; upcoming_events_count: number; by_category: { category: string; count: number }[] }

export default function StatsTab() {
  const [s, setS] = useState<Stats | null>(null)
  const [error, setError] = useState('')
  useEffect(() => { api.get('/community/stats').then(r => setS(r.data.data)).catch(() => setError('Could not load community statistics.')) }, [])

  if (error) return <div className="card text-red-600">{error}</div>
  if (!s) return <div className="flex justify-center py-10"><LoadingSpinner /></div>
  const cards: [string, number][] = [['Members', s.total_members], ['Confident AI detections', s.total_detections], ['Detections (last 30 days)', s.last_30_days_detections], ['Community posts', s.posts_count], ['Upcoming events', s.upcoming_events_count]]

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {cards.map(([label, value]) => <div key={label} className="card"><p className="text-xs text-gray-500">{label}</p><p className="text-2xl font-bold text-green-700">{value}</p></div>)}
      </div>
      <div className="card">
        <h3 className="font-semibold text-gray-900 mb-4">Community detections by category</h3>
        {s.by_category.length === 0 ? <p className="text-sm text-gray-500 text-center py-8">No detections yet.</p> : (
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={s.by_category}>
              <XAxis dataKey="category" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#15803d" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
      <p className="text-xs text-gray-400">All figures are counted live from the EcoVision AI database.</p>
    </div>
  )
}
