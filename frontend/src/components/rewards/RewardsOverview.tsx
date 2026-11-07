import { Flame, Star, Trophy, Lock, Target } from 'lucide-react'
import { Summary, Challenges, Challenge } from './types'

function Bar({ value, target }: { value: number; target: number }) {
  const pct = Math.min(100, Math.round((value / Math.max(1, target)) * 100))
  return <div className="h-2 bg-gray-100 rounded-full"><div className="h-2 rounded-full bg-green-500 transition-all" style={{ width: `${pct}%` }} /></div>
}

function ChallengeCard({ label, c }: { label: string; c: Challenge }) {
  return (
    <div className={`card ${c.completed ? 'border-green-300 bg-green-50/50' : ''}`}>
      <div className="flex items-center justify-between mb-1">
        <span className="text-xs font-semibold uppercase text-gray-500 flex items-center gap-1"><Target size={13} />{label}</span>
        <span className="badge bg-yellow-100 text-yellow-800">+{c.bonus} pts</span>
      </div>
      <p className="font-medium text-gray-900 mb-2">{c.title}</p>
      <Bar value={c.progress} target={c.target} />
      <p className="text-xs text-gray-500 mt-1">{c.completed ? 'Completed — bonus awarded' : `${c.progress} / ${c.target}`}</p>
    </div>
  )
}

export default function RewardsOverview({ s, ch }: { s: Summary; ch: Challenges | null }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card"><p className="text-sm text-gray-500 flex items-center gap-1"><Star size={14} />Points balance</p><p className="text-3xl font-bold text-green-700">{s.points}</p></div>
        <div className="card"><p className="text-sm text-gray-500">Last 30 days</p><p className="text-3xl font-bold text-gray-900">{s.points_30d}</p></div>
        <div className="card"><p className="text-sm text-gray-500 flex items-center gap-1"><Flame size={14} className="text-orange-500" />Current streak</p><p className="text-3xl font-bold text-orange-600">{s.streak_days} <span className="text-base font-medium">day{s.streak_days === 1 ? '' : 's'}</span></p></div>
        <div className="card"><p className="text-sm text-gray-500">Best streak</p><p className="text-3xl font-bold text-gray-900">{s.best_streak}</p></div>
      </div>
      {ch && <div className="grid md:grid-cols-2 gap-4"><ChallengeCard label="Daily challenge" c={ch.daily} /><ChallengeCard label="Weekly challenge" c={ch.weekly} /></div>}
      <div className="card">
        <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2"><Trophy size={18} className="text-yellow-600" />Badges</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {s.badges.map(b => (
            <div key={b.code} className="rounded-xl border-2 border-yellow-300 bg-yellow-50 p-3 text-center">
              <Trophy className="mx-auto text-yellow-600 mb-1" size={26} />
              <p className="text-sm font-semibold text-gray-900">{b.name}</p>
              <p className="text-xs text-gray-500">{b.description}</p>
              <p className="text-[11px] text-gray-400 mt-1">Earned {new Date(b.earned_at).toLocaleDateString()}</p>
            </div>
          ))}
          {s.next_badges.map(b => (
            <div key={b.code} className="rounded-xl border border-gray-200 bg-gray-50 p-3 text-center">
              <Lock className="mx-auto text-gray-400 mb-1" size={22} />
              <p className="text-sm font-semibold text-gray-600">{b.name}</p>
              <div className="mt-2"><Bar value={b.progress} target={b.target} /></div>
              <p className="text-[11px] text-gray-400 mt-1">{Math.min(b.progress, b.target)} / {b.target}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
