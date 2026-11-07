import { useState } from 'react'
import { CheckCircle, AlertTriangle, Recycle, RotateCcw, CheckCircle2 } from 'lucide-react'
import { Prediction } from '../../types'
import { useNavigate } from 'react-router-dom'
import GuideDetails from '../recycling/GuideDetails'
import RewardToast, { Reward } from './RewardToast'
import CorrectionPicker from './CorrectionPicker'
import RecycleRecommendation from './RecycleRecommendation'
import RecycledThisForm from '../myrecycling/RecycledThisForm'

const CATEGORY_COLORS: Record<string, string> = {
  plastic: 'bg-blue-100 text-blue-800', paper: 'bg-yellow-100 text-yellow-800',
  metal: 'bg-gray-100 text-gray-800', glass: 'bg-green-100 text-green-800',
  cardboard: 'bg-orange-100 text-orange-800', organic: 'bg-lime-100 text-lime-800',
  textile: 'bg-purple-100 text-purple-800', trash: 'bg-red-100 text-red-800',
  rubber: 'bg-gray-800 text-white', battery: 'bg-orange-100 text-orange-800'
}

interface Props { result: Prediction; onReset: () => void }

export default function DetectionResult({ result, onReset }: Props) {
  const navigate = useNavigate()
  const [logging, setLogging] = useState(false)
  const pct = result.confidence ? Math.round(result.confidence) : 0
  const color = pct >= 80 ? 'bg-green-500' : pct >= 60 ? 'bg-yellow-500' : 'bg-red-500'

  return (
    <div className="max-w-2xl space-y-4">
      <div className="card border-2 border-green-200">
        <div className="flex items-center gap-3 mb-4">
          {result.is_confident
            ? <CheckCircle className="text-green-600" size={24} />
            : <AlertTriangle className="text-yellow-600" size={24} />}
          <div>
            <h2 className="text-lg font-bold text-gray-900">
              {result.is_confident ? 'Detection Complete' : 'Low Confidence Result'}
            </h2>
            <p className="text-sm text-gray-500">AI classification result</p>
          </div>
        </div>
        <div className="flex items-center gap-4 mb-4">
          <span className={`badge text-base px-4 py-2 font-semibold ${CATEGORY_COLORS[result.predicted_category] || 'bg-gray-100 text-gray-800'}`}>
            {result.predicted_category?.toUpperCase() || 'UNCERTAIN'}
          </span>
          <div className="flex-1">
            <div className="flex justify-between text-sm mb-1">
              <span className="text-gray-600">Confidence</span>
              <span className="font-semibold">{pct}%</span>
            </div>
            <div className="h-2 bg-gray-200 rounded-full">
              <div className={`h-2 rounded-full ${color} transition-all`} style={{ width: `${pct}%` }} />
            </div>
          </div>
        </div>
        {!result.is_confident && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 text-sm text-yellow-800 mb-4">
            Unable to classify confidently. The item may be a material the AI was not trained on, or the photo is unclear. Choose the correct material below to get the right guide.
          </div>
        )}
        {result.recycling_tip && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-3 text-sm text-green-800">
            <strong>Recycling tip:</strong> {result.recycling_tip}
          </div>
        )}
      </div>
      {result.top_predictions?.length > 0 && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Top Predictions</h3>
          {result.top_predictions.map((p, i) => (
            <div key={i} className="flex items-center gap-3 mb-2">
              <span className="text-xs w-24 text-gray-600 capitalize">{p.category}</span>
              <div className="flex-1 h-2 bg-gray-200 rounded-full">
                <div className="h-2 bg-green-500 rounded-full" style={{ width: `${Math.round(p.confidence * 100)}%` }} />
              </div>
              <span className="text-xs text-gray-500 w-10 text-right">{Math.round(p.confidence * 100)}%</span>
            </div>
          ))}
        </div>
      )}
      {(result as Prediction & { reward?: Reward }).reward && <RewardToast reward={(result as Prediction & { reward: Reward }).reward} />}
      <CorrectionPicker predictionId={result.id} uncertain={!result.is_confident} />
      {result.is_confident && <RecycleRecommendation category={result.predicted_category} />}
      {result.is_confident && <GuideDetails category={result.predicted_category} />}
      {logging && <div className="card"><h3 className="font-semibold text-gray-900 mb-3">I recycled this</h3>
        <RecycledThisForm material={result.predicted_category} predictionId={result.id} /></div>}
      <div className="flex flex-wrap gap-3">
        {result.is_confident && <button onClick={() => navigate(`/dashboard/centres?material=${result.predicted_category}`)} className="btn-primary">
          <Recycle size={18} /> Find Recycling Centres
        </button>}
        <button onClick={() => setLogging(!logging)} className="btn-secondary"><CheckCircle2 size={18} /> I Recycled This</button>
        <button onClick={onReset} className="btn-secondary"><RotateCcw size={18} /> Analyze Another</button>
      </div>
    </div>
  )
}
