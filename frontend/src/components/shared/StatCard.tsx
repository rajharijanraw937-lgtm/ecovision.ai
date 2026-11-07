import { LucideIcon } from 'lucide-react'
interface Props { title: string; value: string | number; icon: LucideIcon; color?: string; subtitle?: string }
export default function StatCard({ title, value, icon: Icon, color = 'green', subtitle }: Props) {
  const colors: Record<string, string> = {
    green: 'bg-green-50 text-green-700', blue: 'bg-blue-50 text-blue-700',
    yellow: 'bg-yellow-50 text-yellow-700', red: 'bg-red-50 text-red-700',
    purple: 'bg-purple-50 text-purple-700', gray: 'bg-gray-100 text-gray-700'
  }
  return (
    <div className="card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500 font-medium">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
          {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
        </div>
        <div className={`p-3 rounded-xl ${colors[color] || colors.green}`}>
          <Icon size={22} />
        </div>
      </div>
    </div>
  )
}
