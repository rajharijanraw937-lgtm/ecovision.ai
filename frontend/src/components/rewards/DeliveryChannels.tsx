import { useEffect, useState } from 'react'
import { MonitorSmartphone, Send, Mail } from 'lucide-react'
import api from '../../services/api'
import { pushSupported, currentSubscription, enablePush, disablePush } from '../../utils/push'

interface Channels {
  email: { available: boolean; enabled: boolean; address: string; custom_address: string | null }
  push: { enabled: boolean; public_key: string; devices: number }
}
const errText = (e: unknown, f: string) => (e as { response?: { data?: { message?: string } }; message?: string })?.response?.data?.message || (e as Error)?.message || f

export default function DeliveryChannels({ onSent }: { onSent?: () => void }) {
  const [ch, setCh] = useState<Channels | null>(null)
  const [thisDevice, setThisDevice] = useState(false)
  const [busy, setBusy] = useState<string | null>(null)
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null)

  const [emailAddr, setEmailAddr] = useState('')
  const load = async () => {
    try {
      const c: Channels = (await api.get('/notifications/channels')).data.data
      setCh(c); setEmailAddr(c.email.custom_address || ''); setThisDevice(!!(await currentSubscription()))
    } catch { setMsg({ ok: false, t: 'Could not load delivery settings.' }) }
  }
  const savePrefs = (data: object, ok: string) => run('email', () => api.put('/rewards/preferences', data), ok)
  useEffect(() => { load() }, [])

  const run = async (key: string, fn: () => Promise<unknown>, ok: string) => {
    setBusy(key); setMsg(null)
    try { await fn(); setMsg({ ok: true, t: ok }); await load() } catch (e) { setMsg({ ok: false, t: errText(e, 'Action failed.') }) } finally { setBusy(null) }
  }
  const [results, setResults] = useState<{ channel: string; result: string }[] | null>(null)
  const sendTest = () => run('test', async () => {
    setResults(null)
    setResults((await api.post('/notifications/channels/test')).data.data)
    onSent?.()
  }, 'Test finished — results per channel below.')
  const LABEL: Record<string, string> = { in_app: 'In-app (bell)', email: 'Email', sms: 'SMS', push: 'Browser' }

  if (!ch) return <div className="card text-sm text-gray-500">{msg?.t || 'Loading delivery settings...'}</div>
  return (
    <div className="card space-y-3">
      <h3 className="font-semibold text-gray-900">Where to notify me</h3>
      <p className="text-xs text-gray-500">In-app notifications (the bell) are always on. Email and browser / phone notifications are optional.</p>
      <div className="space-y-2">
        <div className="flex items-start justify-between gap-3">
          <div><p className="text-sm font-medium flex items-center gap-2"><Mail size={15} />Email notifications</p>
            <p className="text-xs text-gray-500">{!ch.email.available ? 'Email server not configured by admin yet.'
              : ch.email.enabled ? `On — sent to ${ch.email.address}.` : 'Off.'}</p></div>
          <input type="checkbox" className="h-4 w-4 mt-1 accent-green-700" aria-label="Email notifications" disabled={busy === 'email'} checked={ch.email.enabled}
            onChange={() => savePrefs({ email_enabled: !ch.email.enabled }, ch.email.enabled ? 'Email notifications turned off.' : 'Email notifications turned on.')} />
        </div>
        {ch.email.enabled && <div className="flex gap-2">
          <input type="email" className="input-field text-sm flex-1" placeholder={ch.email.address} aria-label="Notification email address"
            value={emailAddr} onChange={e => setEmailAddr(e.target.value)} />
          <button disabled={busy === 'email'} onClick={() => savePrefs({ notify_email: emailAddr }, 'Notification email saved.')} className="btn-secondary text-sm py-1.5">Save</button>
        </div>}
      </div>
      <div className="flex items-start justify-between gap-3">
        <div><p className="text-sm font-medium flex items-center gap-2"><MonitorSmartphone size={15} />Browser / phone notifications</p>
          <p className="text-xs text-gray-500">{!pushSupported() ? 'Not supported in this browser (on iPhone, add the site to your Home Screen first).'
            : thisDevice ? `On for this device (${ch.push.devices} device${ch.push.devices === 1 ? '' : 's'} total).` : 'Off on this device.'}</p></div>
        <input type="checkbox" className="h-4 w-4 mt-1 accent-green-700" aria-label="Browser notifications" disabled={!pushSupported() || busy === 'push'} checked={thisDevice}
          onChange={() => thisDevice ? run('push', disablePush, 'Browser notifications turned off on this device.') : run('push', () => enablePush(ch.push.public_key), 'Browser notifications turned on for this device.')} />
      </div>
      <button onClick={sendTest} disabled={busy === 'test'} className="btn-secondary text-sm py-1.5"><Send size={14} />{busy === 'test' ? 'Sending...' : 'Send me a test'}</button>
      {msg && <p role="status" className={`text-sm rounded-md px-3 py-2 ${msg.ok ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-700'}`}>{msg.t}</p>}
      {results && <ul className="text-sm space-y-1" aria-label="Test results">{results.filter(r => r.channel !== 'sms').map((r, i) => (
        <li key={i} className="flex justify-between gap-3"><span>{LABEL[r.channel] || r.channel}</span>
          <span className={r.result === 'ok' ? 'text-green-700' : r.result.startsWith('off') ? 'text-gray-500' : 'text-amber-700'}>{r.result === 'ok' ? 'Delivered' : r.result}</span></li>))}</ul>}
    </div>
  )
}
