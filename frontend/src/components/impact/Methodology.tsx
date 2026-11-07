import { BookOpenCheck } from 'lucide-react'

export interface Factor { material: string; co2e_kg_per_kg: number | null; source: string | null; notes: string }
export interface Method { formula: string; factors: Factor[]; disclaimer: string }

export default function Methodology({ m }: { m: Method }) {
  return (
    <div className="card">
      <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2"><BookOpenCheck size={18} />Methodology & sources</h3>
      <p className="text-sm text-gray-600 mb-2">{m.disclaimer}</p>
      <p className="text-xs bg-gray-50 rounded p-2 font-mono text-gray-700 mb-3">{m.formula}</p>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="text-left text-xs text-gray-500 uppercase border-b"><th className="py-2 pr-3">Material</th><th className="py-2 pr-3">kg CO2e avoided per kg</th><th className="py-2">Basis / source</th></tr></thead>
          <tbody>
            {m.factors.map(f => (
              <tr key={f.material} className="border-b border-gray-50 align-top">
                <td className="py-2 pr-3 capitalize font-medium">{f.material}</td>
                <td className="py-2 pr-3">{f.co2e_kg_per_kg ?? <span className="text-gray-400">Not available (no verified factor)</span>}</td>
                <td className="py-2 text-xs text-gray-500">{f.notes}{f.source && <> <a href={f.source.split(' — ')[1]} target="_blank" rel="noopener noreferrer" className="text-green-700 underline">source</a></>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-gray-400 mt-2">Energy and water savings are not shown: no verified per-kg factor was used. Detections without a logged weight are not counted.</p>
    </div>
  )
}
