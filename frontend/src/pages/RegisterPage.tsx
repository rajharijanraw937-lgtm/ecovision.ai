import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Leaf } from 'lucide-react'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import BackButton from '../components/auth/BackButton'
import useSignOutOnArrival from '../hooks/useSignOutOnArrival'

export default function RegisterPage() {
  const { updateUser } = useAuth()
  useSignOutOnArrival()
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', email: '', phone: '', city: '', password: '', confirm_password: '' })
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState('')

  const set = (k: string) => (e: React.ChangeEvent<HTMLInputElement>) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setErrors({})
    setApiError('')
    setLoading(true)
    try {
      const res = await api.post('/auth/register', form)
      const { token, user } = res.data.data
      localStorage.setItem('token', token)
      localStorage.setItem('user', JSON.stringify(user))
      updateUser(user)
      navigate('/dashboard')
    } catch (err: unknown) {
      const e = err as { response?: { data?: { errors?: Record<string, string>; message?: string } } }
      if (e.response?.data?.errors) setErrors(e.response.data.errors)
      else setApiError(e.response?.data?.message || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fields = [
    { key: 'full_name', label: 'Full Name', type: 'text', placeholder: 'Jane Smith' },
    { key: 'email', label: 'Email Address', type: 'email', placeholder: 'jane@example.com' },
    { key: 'phone', label: 'Phone Number', type: 'tel', placeholder: '+61 400 000 000' },
    { key: 'city', label: 'City', type: 'text', placeholder: 'Sydney' },
    { key: 'password', label: 'Password', type: 'password', placeholder: '••••••••' },
    { key: 'confirm_password', label: 'Confirm Password', type: 'password', placeholder: '••••••••' },
  ]

  return (
    <div className="relative min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <BackButton />
      <div className="bg-white rounded-2xl shadow-lg p-8 w-full max-w-md">
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-green-100 mb-3">
            <Leaf className="text-green-700" size={28} />
          </div>
          <h1 className="text-2xl font-bold">Create your account</h1>
          <p className="text-gray-500 text-sm mt-1">Join EcoVision AI today</p>
        </div>
        {apiError && <div className="bg-red-50 text-red-700 text-sm rounded-lg p-3 mb-4">{apiError}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          {fields.map(({ key, label, type, placeholder }) => (
            <div key={key}>
              <label className="label">{label}</label>
              <input type={type} value={form[key as keyof typeof form]}
                onChange={set(key)} placeholder={placeholder}
                className={`input-field ${errors[key] ? 'border-red-400' : ''}`} />
              {errors[key] && <p className="text-red-500 text-xs mt-1">{errors[key]}</p>}
            </div>
          ))}
          <button type="submit" disabled={loading} className="btn-primary w-full justify-center mt-2">
            {loading ? 'Creating account...' : 'Create Account'}
          </button>
        </form>
        <p className="text-center text-sm text-gray-500 mt-4">
          Already have an account?{' '}
          <Link to="/login" className="text-green-700 font-semibold hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  )
}
