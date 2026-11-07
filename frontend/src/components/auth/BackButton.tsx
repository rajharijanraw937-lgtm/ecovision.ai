import { useNavigate } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'

/** Top-left "Back" on the sign-in pages: previous page, or home when opened directly. */
export default function BackButton() {
  const navigate = useNavigate()
  const back = () => (window.history.state?.idx > 0 ? navigate(-1) : navigate('/'))
  return (
    <button type="button" onClick={back} className="absolute top-4 left-4 z-20 inline-flex items-center gap-2 rounded-full bg-white/90 border border-green-100 shadow-sm px-4 py-2 text-sm font-semibold text-[#064E3B] hover:bg-white">
      <ArrowLeft size={18} />Back
    </button>
  )
}
