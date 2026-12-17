import { createContext, useContext, useEffect, useState } from 'react'
import { authService, warmupBackend } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const cached = localStorage.getItem('cc_user')
      return cached ? JSON.parse(cached) : null
    } catch {
      return null
    }
  })
  const [token, setToken] = useState(() => localStorage.getItem('cc_access_token'))
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('cc_access_token')))

  useEffect(() => {
    warmupBackend()
  }, [])

  useEffect(() => {
    let active = true
    async function hydrateUser() {
      if (!token) {
        setLoading(false)
        return
      }
      try {
        const me = await authService.me()
        if (active) {
          setUser(me)
          localStorage.setItem('cc_user', JSON.stringify(me))
        }
      } catch {
        if (active) {
          localStorage.removeItem('cc_access_token')
          localStorage.removeItem('cc_user')
          setToken(null)
          setUser(null)
        }
      } finally {
        if (active) setLoading(false)
      }
    }
    hydrateUser()
    return () => {
      active = false
    }
  }, [token])

  const login = async (email, password) => {
    const data = await authService.login({ email, password })
    localStorage.setItem('cc_access_token', data.access_token)
    localStorage.setItem('cc_user', JSON.stringify(data.user))
    setToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  const register = async (fullName, email, password) => {
    const data = await authService.register({
      full_name: fullName,
      email,
      password,
    })
    localStorage.setItem('cc_access_token', data.access_token)
    localStorage.setItem('cc_user', JSON.stringify(data.user))
    setToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  const logout = () => {
    localStorage.removeItem('cc_access_token')
    localStorage.removeItem('cc_user')
    setToken(null)
    setUser(null)
  }

  const refreshUser = async () => {
    const me = await authService.me()
    setUser(me)
    localStorage.setItem('cc_user', JSON.stringify(me))
    return me
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: Boolean(token && user),
        loading,
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
