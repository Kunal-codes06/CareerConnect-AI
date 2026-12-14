import { useEffect, useState } from 'react'
import { KeyRound, ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { authService, getApiErrorMessage, jobsService } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'

export default function SettingsPage() {
  const { user, refreshUser } = useAuth()
  const [consent, setConsent] = useState(Boolean(user?.ai_processing_consent))
  const [sources, setSources] = useState([])

  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    setConsent(Boolean(user?.ai_processing_consent))
  }, [user])

  useEffect(() => {
    jobsService
      .getSourcesStatus()
      .then((res) => setSources(res.sources || []))
      .catch(() => {})
  }, [])

  const handleToggleConsent = async () => {
    setError('')
    setMessage('')
    try {
      const next = !consent
      await authService.updateConsent(next)
      await refreshUser()
      setConsent(next)
      setMessage(`AI external processing consent ${next ? 'enabled' : 'disabled'}.`)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not update AI consent.'))
    }
  }

  const handlePasswordChange = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')
    try {
      await authService.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      setCurrentPassword('')
      setNewPassword('')
      setMessage('Password updated successfully.')
    } catch (err) {
      setError(getApiErrorMessage(err, 'Password update failed.'))
    }
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Settings & Privacy Controls</h1>
        <p className="text-sm text-slate-600">
          Manage your AI processing consent, password security, and view backend API configuration status.
        </p>
      </div>

      <ErrorBanner message={error} />
      {message && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800">
          {message}
        </div>
      )}

      {/* AI Privacy & Consent */}
      <div className="card-surface p-6 space-y-3">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-blue-600" />
              External AI Processing Consent (Google Gemini)
            </h2>
            <p className="mt-1 text-xs text-slate-600 max-w-2xl">
              Your uploaded resumes are private and never shared publicly. Enable this setting only if you consent to sending extracted resume and profile context to Google Gemini API for enhanced AI evaluations.
            </p>
          </div>
          <button
            type="button"
            onClick={handleToggleConsent}
            className={consent ? 'btn-primary' : 'btn-secondary'}
          >
            {consent ? 'Consent Enabled (Click to Disable)' : 'Enable AI Consent'}
          </button>
        </div>
      </div>

      {/* Password Update */}
      <form onSubmit={handlePasswordChange} className="card-surface p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <KeyRound className="h-5 w-5 text-violet-600" />
          Change Account Password
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Current Password
            </label>
            <input
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              New Password (min 8 chars, letters + numbers)
            </label>
            <input
              type="password"
              required
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>
        <button type="submit" className="btn-primary">
          Update Password
        </button>
      </form>

      {/* External Sources Status */}
      <div className="card-surface p-6 space-y-3">
        <h2 className="text-base font-bold text-slate-900">External Job Integrations Status</h2>
        <p className="text-xs text-slate-500">
          API keys are kept strictly on the backend server via environment variables and are never exposed to browser JavaScript.
        </p>
        <div className="divide-y divide-slate-100 text-sm">
          {sources.map((s) => (
            <div key={s.id} className="py-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-semibold text-slate-900">{s.name}</p>
                <p className="text-xs text-slate-500">{s.setup_hint}</p>
              </div>
              <span
                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  s.configured
                    ? 'bg-emerald-50 text-emerald-700'
                    : 'bg-amber-50 text-amber-700'
                }`}
              >
                {s.configured ? 'Configured' : 'Requires Setup'}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
