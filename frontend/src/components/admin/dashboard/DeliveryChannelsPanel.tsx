/* "Delivery channels" side panel for AdminBroadcast. */
import { Mail, MessageSquare, Smartphone } from 'lucide-react'
import { Panel, Tag } from '../ui'

export interface Channels {
  email: { available: boolean; enabled: boolean; address: string | null }
  sms: { available: boolean; enabled: boolean; phone: string | null }
  push: { enabled: boolean; devices: number }
}

export function DeliveryChannelsPanel({ channels }: { channels: Channels | null }) {
  return (
    <Panel title="Delivery channels">
      <p className="text-sm text-slate-600 mb-3">Every broadcast appears in-app via the notification bell for all recipients. Users who have switched on email, SMS or push also receive it there.</p>
      <div className="space-y-2.5">
        <div className="flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm text-slate-700"><Mail size={14} /> Your email{channels?.email.address ? ` (${channels.email.address})` : ''}</span>
          {channels ? (channels.email.available ? <Tag tone="emerald">Configured</Tag> : <Tag tone="slate">Not configured</Tag>) : <Tag tone="slate">…</Tag>}
        </div>
        <div className="flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm text-slate-700"><MessageSquare size={14} /> Your SMS{channels?.sms.phone ? ` (${channels.sms.phone})` : ''}</span>
          {channels ? (channels.sms.available ? <Tag tone="emerald">Configured</Tag> : <Tag tone="slate">Not configured</Tag>) : <Tag tone="slate">…</Tag>}
        </div>
        <div className="flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm text-slate-700"><Smartphone size={14} /> Push devices</span>
          <Tag tone={channels && channels.push.devices > 0 ? 'emerald' : 'slate'}>{channels?.push.devices ?? 0}</Tag>
        </div>
      </div>
    </Panel>
  )
}
