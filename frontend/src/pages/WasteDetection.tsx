import { useState, useRef, useCallback } from 'react'
import { Upload, X, Scan, AlertTriangle } from 'lucide-react'
import api from '../services/api'
import PageHeader from '../components/shared/PageHeader'
import { Prediction } from '../types'
import DetectionResult from '../components/detection/DetectionResult'

export default function WasteDetection() {
  const [image, setImage] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [result, setResult] = useState<Prediction | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const ALLOWED = ['image/jpeg', 'image/png', 'image/webp']
  const MAX_SIZE = 16 * 1024 * 1024

  const setFile = (file: File) => {
    if (!ALLOWED.includes(file.type)) { setError('Unsupported format. Use JPG, PNG, or WEBP.'); return }
    if (file.size > MAX_SIZE) { setError('File too large. Maximum 16 MB.'); return }
    setError('')
    setImage(file)
    setPreview(URL.createObjectURL(file))
    setResult(null)
  }

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault(); setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) setFile(file)
  }, [])

  const handleAnalyze = async () => {
    if (!image) return
    setLoading(true); setError('')
    const form = new FormData()
    form.append('image', image)
    try {
      const res = await api.post('/predict/image', form, { headers: { 'Content-Type': 'multipart/form-data' } })
      setResult(res.data.data)
    } catch (e: unknown) {
      const err = e as { response?: { data?: { message?: string } } }
      setError(err.response?.data?.message || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const reset = () => { setImage(null); setPreview(null); setResult(null); setError('') }

  return (
    <div>
      <PageHeader title="Analyze Waste" subtitle="Upload an image for AI-powered waste classification" />
      {!result ? (
        <div className="max-w-2xl">
          <div
            onDragOver={e => { e.preventDefault(); setDragging(true) }}
            onDragLeave={() => setDragging(false)}
            onDrop={onDrop}
            onClick={() => !preview && inputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-8 text-center transition-all cursor-pointer ${dragging ? 'border-green-500 bg-green-50' : 'border-gray-300 hover:border-green-400 hover:bg-gray-50'}`}>
            <input ref={inputRef} type="file" accept=".jpg,.jpeg,.png,.webp" className="hidden"
              onChange={e => e.target.files?.[0] && setFile(e.target.files[0])} />
            {preview ? (
              <div className="relative inline-block">
                <img src={preview} alt="Preview" className="max-h-64 rounded-xl mx-auto" />
                <button onClick={e => { e.stopPropagation(); reset() }}
                  className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full p-1 hover:bg-red-600">
                  <X size={14} />
                </button>
              </div>
            ) : (
              <div>
                <Upload className="mx-auto text-gray-400 mb-3" size={40} />
                <p className="text-gray-600 font-medium">Drop an image here or click to browse</p>
                <p className="text-gray-400 text-sm mt-1">JPG, PNG, WEBP – max 16 MB</p>
              </div>
            )}
          </div>
          {error && (
            <div className="flex items-center gap-2 bg-red-50 text-red-700 rounded-lg p-3 mt-4 text-sm">
              <AlertTriangle size={16} />  {error}
            </div>
          )}
          <div className="flex gap-3 mt-4">
            <button onClick={handleAnalyze} disabled={!image || loading} className="btn-primary">
              {loading ? <span className="animate-spin rounded-full h-4 w-4 border-t-2 border-white" /> : <Scan size={18} />}
              {loading ? 'Analyzing...' : 'Analyze Waste'}
            </button>
            {image && <button onClick={reset} className="btn-secondary">Remove Image</button>}
          </div>
          <div className="card mt-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">Tips for best results</h3>
            <ul className="text-sm text-gray-500 space-y-1 list-disc list-inside">
              <li>Use clear, well-lit images of a single waste item</li>
              <li>Avoid blurry or heavily compressed photos</li>
              <li>Show the whole item, not just part of it</li>
              <li>Low confidence predictions may need a clearer photo</li>
            </ul>
          </div>
        </div>
      ) : (
        <DetectionResult result={result} onReset={reset} />
      )}
    </div>
  )
}
