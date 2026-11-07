import { useEffect, useRef } from 'react'
import { useAuth } from '../context/AuthContext'

/** Login/Register always show their form: a session left in this browser is signed out on arrival (never auto-opened). */
export default function useSignOutOnArrival() {
  const { user, isLoading, logout } = useAuth()
  const done = useRef(false)
  useEffect(() => {
    if (isLoading || done.current) return
    done.current = true  // only on arrival, so a fresh login/registration here is not undone
    if (user) logout()
  }, [isLoading])  // eslint-disable-line react-hooks/exhaustive-deps
}
