import { useState } from 'react'
import { BookOpen, HelpCircle, ChevronDown, ChevronUp } from 'lucide-react'
import PageHeader from '../components/shared/PageHeader'
import RecyclingQuiz from '../components/education/RecyclingQuiz'
import LearnTab from '../components/education/LearnTab'

const ARTICLES = [
  { id: 1, title: 'The 3 Rs: Reduce, Reuse, Recycle', category: 'basics', content: 'The waste hierarchy prioritises reducing consumption first, then reusing items, and recycling as a last resort before disposal. Understanding this order helps you make better environmental decisions in daily life.' },
  { id: 2, title: 'How to Read Plastic Recycling Numbers', category: 'plastic', content: 'Plastic resin codes (1–7) identify the polymer type. Code 1 (PET) and 2 (HDPE) are most widely accepted by recyclers and scrap dealers. Codes 3, 6, and 7 are often not accepted. Always check your local municipal guidelines as they vary.' },
  { id: 3, title: 'Common Recycling Mistakes', category: 'basics', content: 'The most common mistakes include "wishful recycling" (putting non-recyclables in hoping they can be recycled), not rinsing containers, bagging recyclables in plastic bags, and including broken glass or sharp items loose in bins.' },
  { id: 4, title: 'E-Waste: The Growing Problem', category: 'e-waste', content: 'Electronic waste contains valuable recoverable materials (gold, copper) but also hazardous substances. Never put e-waste in household bins. Use authorised e-waste collection centres, brand take-back programmes or retailer drop-off points.' },
  { id: 5, title: 'Home Composting Basics', category: 'organic', content: 'Composting diverts food and garden waste from landfill. A healthy compost pile needs "browns" (carbon-rich: dry leaves, cardboard) and "greens" (nitrogen-rich: food scraps, fresh grass). Keep it moist but not wet, and turn regularly.' },
  { id: 6, title: 'Soft Plastics Recycling', category: 'plastic', content: 'Soft plastics (bread bags, cling wrap, bubble wrap) often jam sorting machinery when mixed with other recyclables. Collect clean, dry soft plastics together and give them to a collection point or recycler that accepts plastic film.' },
]

const FAQS = [
  { q: 'Can I recycle pizza boxes?', a: 'Lightly soiled pizza boxes can often be recycled – the cardboard absorbs oil but clean sections are generally fine. Heavily grease-saturated boxes should go to general waste. Check your local municipal guidance.' },
  { q: 'What do I do with old mobile phones?', a: 'Mobile phones are e-waste and should not go in household bins. Give them to an authorised e-waste collection centre or a brand/retailer take-back programme, after wiping your data.' },
  { q: 'Are shredded paper recyclable?', a: 'Shredded paper can clog sorting equipment if loose. Put it in a sealed paper bag or envelope, or add it to your home compost.' },
  { q: 'Can I recycle coffee cups?', a: 'Most takeaway coffee cups have a plastic lining making them difficult to recycle in normal dry-waste streams. Put them in general waste unless a local collection accepts them — or switch to a reusable cup.' },
]

export default function WasteEducation() {
  const [tab, setTab] = useState<'learn' | 'articles' | 'quiz' | 'faq'>('learn')
  const [filter, setFilter] = useState('')
  const [openFaq, setOpenFaq] = useState<number | null>(null)

  const filtered = ARTICLES.filter(a => !filter || a.category === filter)

  return (
    <div>
      <PageHeader title="Waste Education" subtitle="Learn about recycling, waste management, and environmental impact" />
      <div className="flex gap-2 mb-6 border-b border-gray-200 pb-0 overflow-x-auto">
        {(['learn', 'articles', 'quiz', 'faq'] as const).map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium capitalize border-b-2 transition-colors ${tab === t ? 'border-green-700 text-green-700' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            {t === 'quiz' ? 'Recycling Quiz' : t === 'learn' ? 'Guides & Tutorials' : t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>
      {tab === 'articles' && (
        <div>
          <div className="flex gap-2 mb-4 flex-wrap">
            {['', 'basics', 'plastic', 'organic', 'e-waste'].map(c => (
              <button key={c} onClick={() => setFilter(c)}
                className={`px-3 py-1.5 rounded-full text-xs font-medium transition-colors ${filter === c ? 'bg-green-700 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}>
                {c === '' ? 'All' : c.charAt(0).toUpperCase() + c.slice(1)}
              </button>
            ))}
          </div>
          <div className="grid gap-4">{filtered.map(a => (
            <div key={a.id} className="card"><div className="flex items-start gap-3"><BookOpen size={18} className="text-green-700 flex-shrink-0 mt-0.5" /><div><span className="badge bg-gray-100 text-gray-600 text-xs mb-1">{a.category}</span><h3 className="font-semibold text-gray-900 mb-1">{a.title}</h3><p className="text-sm text-gray-600">{a.content}</p></div></div></div>
          ))}</div>
        </div>
      )}
      {tab === 'learn' && <LearnTab />}
      {tab === 'quiz' && <RecyclingQuiz />}
      {tab === 'faq' && (
        <div className="space-y-3 max-w-2xl">
          {FAQS.map((faq, i) => (
            <div key={i} className="card cursor-pointer" onClick={() => setOpenFaq(openFaq === i ? null : i)}>
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2"><HelpCircle size={16} className="text-green-700 flex-shrink-0" /><span className="font-medium text-gray-900 text-sm">{faq.q}</span></div>
                {openFaq === i ? <ChevronUp size={16} className="text-gray-500" /> : <ChevronDown size={16} className="text-gray-500" />}
              </div>
              {openFaq === i && <p className="text-sm text-gray-600 mt-3 pl-6">{faq.a}</p>}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
