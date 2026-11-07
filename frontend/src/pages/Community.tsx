import { useState } from 'react'
import { MessageSquare, Target, CalendarDays, BarChart3 } from 'lucide-react'
import PageHeader from '../components/shared/PageHeader'
import Feed from '../components/community/Feed'
import ChallengesTab from '../components/community/ChallengesTab'
import EventsTab from '../components/community/EventsTab'
import StatsTab from '../components/community/StatsTab'

const TABS = [
  { key: 'feed', label: 'Feed', icon: MessageSquare },
  { key: 'challenges', label: 'Challenges', icon: Target },
  { key: 'events', label: 'Cleanup Events', icon: CalendarDays },
  { key: 'stats', label: 'Community Stats', icon: BarChart3 },
] as const

export default function Community() {
  const [tab, setTab] = useState<(typeof TABS)[number]['key']>('feed')
  return (
    <div>
      <PageHeader title="Community" subtitle="Share tips, join challenges and local cleanups" />
      <div className="flex gap-1 mb-6 border-b border-gray-200 overflow-x-auto">
        {TABS.map(({ key, label, icon: Icon }) => (
          <button key={key} onClick={() => setTab(key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 flex items-center gap-1.5 whitespace-nowrap ${tab === key ? 'border-green-700 text-green-700' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            <Icon size={15} />{label}
          </button>
        ))}
      </div>
      {tab === 'feed' && <Feed />}
      {tab === 'challenges' && <ChallengesTab />}
      {tab === 'events' && <EventsTab />}
      {tab === 'stats' && <StatsTab />}
    </div>
  )
}
