import { useState, useRef, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Camera, CameraOff, Aperture, AlertTriangle, Recycle } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import { Prediction } from '../types'
import GuideDetails from '../components/recycling/GuideDetails'
import RewardToast, { Reward } from '../components/detection/RewardToast'
import CorrectionPicker from '../components/detection/CorrectionPicker'

const GUIDE = 0.75 // share of the square view inside the guide box; only this region is sent to the AI

export default function CameraDetection() {
  const navigate = useNavigate()
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const [active, setActive] = useState(false)
  const [result, setResult] = useState<Prediction | null>(null)
  const [capturing, setCapturing] = useState(false)
  const [error, setError] = useState('')

  const startCamera = async () => {
    setError('')
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false })
      streamRef.current = stream
      if (videoRef.current) { videoRef.current.srcObject = stream; await videoRef.current.play() }
      setActive(true)
    } catch {
      setError('Camera access denied or not available. Please allow camera access in your browser settings.')
    }
  }

  const stopCamera = useCallback(() => {
    streamRef.current?.getTracks().forEach(t => t.stop())
    streamRef.current = null
    if (videoRef.current) videoRef.current.srcObject = null
    setActive(false)
  }, [])

  useEffect(() => () => stopCamera(), [stopCamera])

  const captureFrame = async () => {
    if (!videoRef.current || !canvasRef.current || !active) return
    setCapturing(true)
    const canvas = canvasRef.current
    const video = videoRef.current
    // The view is square (object-cover), so the guide box is the centre GUIDE share of the shorter side.
    const side = Math.round(Math.min(video.videoWidth, video.videoHeight) * GUIDE)
    canvas.width = side
    canvas.height = side
    canvas.getContext('2d')?.drawImage(video, (video.videoWidth - side) / 2, (video.videoHeight - side) / 2, side, side, 0, 0, side, side)
    canvas.toBlob(async blob => {
      if (!blob) { setCapturing(false); return }
      const form = new FormData()
      form.append('frame', blob, 'frame.jpg')
      try {
        const res = await api.post('/predict/frame', form, { headers: { 'Content-Type': 'multipart/form-data' } })
        setResult(res.data.data)
      } catch (e) {
        const err = e as { response?: { data?: { message?: string } } }
        setResult(null)
        setError(err.response?.data?.message || 'Classification failed. Please try again.')
      } finally {
        setCapturing(false)
      }
    }, 'image/jpeg', 0.9)
  }

  return (
    <div>
      <PageHeader title="Live Camera Detection" subtitle="Use your camera for real-time waste classification" />
      <div className="max-w-2xl">
        {error && (
          <div className="flex items-center gap-2 bg-red-50 text-red-700 rounded-lg p-3 mb-4 text-sm">
            <AlertTriangle size={16} /> {error}
          </div>
        )}
        <div className="card mb-4">
          <div className="relative bg-gray-900 rounded-xl overflow-hidden aspect-square max-h-[70vh] mx-auto flex items-center justify-center mb-3">
            <video ref={videoRef} className={`w-full h-full object-cover ${active ? '' : 'hidden'}`} playsInline muted />
            {active && <div className="absolute border-4 border-white/90 rounded-xl shadow-[0_0_0_9999px_rgba(0,0,0,0.35)] pointer-events-none" style={{ width: `${GUIDE * 100}%`, height: `${GUIDE * 100}%` }} />}
            {!active && (
              <div className="text-center text-gray-400">
                <Camera size={48} className="mx-auto mb-2 opacity-50" />
                <p className="text-sm">Camera not active</p>
              </div>
            )}
          </div>
          <canvas ref={canvasRef} className="hidden" />
          {active && <p className="text-xs text-gray-500 mb-3 text-center">Hold one item inside the white box, close to the camera, on a plain background with good light.</p>}
          <div className="flex gap-3">
            {!active ? (
              <button onClick={startCamera} className="btn-primary"><Camera size={18} /> Start Camera</button>
            ) : (
              <>
                <button onClick={captureFrame} disabled={capturing} className="btn-primary">
                  <Aperture size={18} /> {capturing ? 'Analyzing...' : 'Capture & Analyze'}
                </button>
                <button onClick={stopCamera} className="btn-danger"><CameraOff size={18} /> Stop Camera</button>
              </>
            )}
          </div>
        </div>
        {result && (
          <div className="card border-green-200 border-2">
            <h3 className="font-semibold text-gray-900 mb-3">Last Result</h3>
            <div className="flex items-center gap-4">
              <div className={`px-4 py-2 rounded-full text-sm font-bold uppercase ${result.is_confident ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}`}>
                {result.is_confident ? result.predicted_category : 'Not sure'}
              </div>
              <div className="flex-1">
                <div className="text-sm text-gray-600">Confidence: <strong>{result.confidence}%</strong></div>
                {result.recycling_tip && <p className="text-xs text-gray-500 mt-1">{result.recycling_tip}</p>}
              </div>
            </div>
            {result.is_confident && <button onClick={() => navigate(`/dashboard/centres?material=${result.predicted_category}`)} className="btn-primary mt-4">
              <Recycle size={18} /> Find Recycling Centres
            </button>}
          </div>
        )}
        {(result as (Prediction & { reward?: Reward }) | null)?.reward && <div className="mt-4"><RewardToast reward={(result as Prediction & { reward: Reward }).reward} /></div>}
        {result && <div className="mt-4"><CorrectionPicker key={result.id} predictionId={result.id} uncertain={!result.is_confident} /></div>}
        {result?.is_confident && <div className="mt-4"><GuideDetails category={result.predicted_category} /></div>}
      </div>
    </div>
  )
}
