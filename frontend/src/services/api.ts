import axios from 'axios'
import { markUtc } from '../utils/utcDates'

const api = axios.create({ baseURL: '/api', timeout: 30000 })

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  r => { r.data = markUtc(r.data); return r },
  err => {
    // A 401 on login/register means wrong credentials, not an expired session: let the form show the error.
    const isAuthForm = /\/auth\/(login|register)$|\/password-reset\//.test(err.config?.url || '')
    if (err.response?.status === 401 && !isAuthForm) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'  // one login page for every role
    }
    return Promise.reject(err)
  }
)

export default api
