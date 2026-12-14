import { useEffect, useState } from 'react'
import { Bookmark, ClipboardList, ExternalLink, Plus, Trash2 } from 'lucide-react'
import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'
import { applicationsService, getApiErrorMessage } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge from '../components/common/StatusBadge'

const STATUSES = [
  'Saved',
  'Applied',
  'Interview Scheduled',
  'Assessment Pending',
  'Selected',
  'Rejected',
  'Withdrawn',
]

const STATUS_BADGE_COLORS = {
  Saved: 'slate',
  Applied: 'blue',
  'Interview Scheduled': 'violet',
  'Assessment Pending': 'amber',
  Selected: 'green',
  Rejected: 'red',
  Withdrawn: 'slate',
}

const CHART_COLORS = ['#2563eb', '#7c3aed', '#10b981', '#f59e0b', '#e11d48', '#64748b']

export default function ApplicationTrackerPage() {
  const [applications, setApplications] = useState([])
  const [savedJobs, setSavedJobs] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [newApp, setNewApp] = useState({
    company_name: '',
    job_role: '',
    job_link: '',
    status: 'Applied',
    application_date: new Date().toISOString().slice(0, 10),
    interview_date: '',
    personal_notes: '',
  })

  const loadAll = async () => {
    setLoading(true)
    setError('')
    try {
      const [apps, saved, stats] = await Promise.all([
        applicationsService.list(),
        applicationsService.listSaved(),
        applicationsService.analytics(),
      ])
      setApplications(apps || [])
      setSavedJobs(saved || [])
      setAnalytics(stats || null)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to load application tracker.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await applicationsService.create(newApp)
      setNewApp({
        company_name: '',
        job_role: '',
        job_link: '',
        status: 'Applied',
        application_date: new Date().toISOString().slice(0, 10),
        interview_date: '',
        personal_notes: '',
      })
      await loadAll()
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not add application.'))
    }
  }

  const handleStatusChange = async (id, status) => {
    try {
      await applicationsService.update(id, { status })
      await loadAll()
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not update status.'))
    }
  }

  const handleDeleteApp = async (id) => {
    try {
      await applicationsService.delete(id)
      await loadAll()
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not delete application.'))
    }
  }

  const handleConvertSaved = async (saved) => {
    try {
      await applicationsService.create({
        job_id: saved.job.id,
        company_name: saved.job.company_name,
        job_role: saved.job.title,
        job_link: saved.job.original_url,
        status: 'Applied',
        application_date: new Date().toISOString().slice(0, 10),
      })
      await loadAll()
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not move saved job to applications.'))
    }
  }

  const handleRemoveSaved = async (savedId) => {
    try {
      await applicationsService.removeSaved(savedId)
      await loadAll()
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not remove saved job.'))
    }
  }

  const pieData = analytics
    ? Object.entries(analytics.status_breakdown || {})
        .filter(([, count]) => count > 0)
        .map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Job Application Tracker</h1>
        <p className="text-sm text-slate-600">
          Manually log and track your applications, interviews, and saved vacancies. External job applications are always submitted directly by you.
        </p>
      </div>

      <ErrorBanner message={error} onRetry={loadAll} />

      {/* Analytics Summary */}
      {analytics && (
        <div className="grid grid-cols-2 lg:grid-cols-6 gap-4">
          {[
            { label: 'Total Tracked', value: analytics.total_applications },
            { label: 'Active', value: analytics.active_applications },
            { label: 'Interviews', value: analytics.interviews },
            { label: 'Offers / Selected', value: analytics.offers },
            { label: 'Rejections', value: analytics.rejections },
          ].map((stat) => (
            <div key={stat.label} className="card-surface p-4">
              <p className="text-xs font-semibold text-slate-500">{stat.label}</p>
              <p className="mt-1 text-2xl font-extrabold text-slate-900">{stat.value}</p>
            </div>
          ))}
          <div className="card-surface p-3 col-span-2 lg:col-span-1 flex items-center justify-center">
            {pieData.length > 0 ? (
              <div className="h-20 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={18} outerRadius={34}>
                      {pieData.map((_, i) => (
                        <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <span className="text-xs text-slate-400">No chart data yet</span>
            )}
          </div>
        </div>
      )}

      {/* Add Application Form */}
      <form onSubmit={handleCreate} className="card-surface p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <Plus className="h-4 w-4 text-blue-600" />
          Log a New Application
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <input
            required
            value={newApp.company_name}
            onChange={(e) => setNewApp({ ...newApp, company_name: e.target.value })}
            placeholder="Company Name *"
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            required
            value={newApp.job_role}
            onChange={(e) => setNewApp({ ...newApp, job_role: e.target.value })}
            placeholder="Job Role *"
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm"
          />
          <select
            value={newApp.status}
            onChange={(e) => setNewApp({ ...newApp, status: e.target.value })}
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <input
            type="date"
            value={newApp.application_date}
            onChange={(e) => setNewApp({ ...newApp, application_date: e.target.value })}
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            value={newApp.job_link}
            onChange={(e) => setNewApp({ ...newApp, job_link: e.target.value })}
            placeholder="Job Posting URL (optional)"
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm sm:col-span-2"
          />
          <input
            type="date"
            value={newApp.interview_date}
            onChange={(e) => setNewApp({ ...newApp, interview_date: e.target.value })}
            title="Interview Date (optional)"
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            value={newApp.personal_notes}
            onChange={(e) => setNewApp({ ...newApp, personal_notes: e.target.value })}
            placeholder="Personal notes (referral, round, etc.)"
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm"
          />
        </div>
        <button type="submit" className="btn-primary">
          Add to Tracker
        </button>
      </form>

      {/* Applications List */}
      <div className="card-surface p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <ClipboardList className="h-4 w-4 text-blue-600" />
          Tracked Applications ({applications.length})
        </h2>

        {loading ? (
          <div className="h-24 rounded-xl bg-slate-100 animate-pulse" />
        ) : applications.length === 0 ? (
          <p className="text-sm text-slate-500">No applications logged yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2.5 pr-4">Role & Company</th>
                  <th className="py-2.5 pr-4">Applied</th>
                  <th className="py-2.5 pr-4">Interview</th>
                  <th className="py-2.5 pr-4">Status</th>
                  <th className="py-2.5 pr-4">Notes</th>
                  <th className="py-2.5">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {applications.map((app) => (
                  <tr key={app.id}>
                    <td className="py-3 pr-4">
                      <p className="font-bold text-slate-900">{app.job_role}</p>
                      <p className="text-xs text-slate-600">{app.company_name}</p>
                      {app.job_link && (
                        <a
                          href={app.job_link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 text-xs text-blue-600 hover:underline mt-0.5"
                        >
                          Link <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </td>
                    <td className="py-3 pr-4 text-xs text-slate-600">
                      {app.application_date || '—'}
                    </td>
                    <td className="py-3 pr-4 text-xs text-slate-600">
                      {app.interview_date || '—'}
                    </td>
                    <td className="py-3 pr-4">
                      <div className="flex flex-col gap-1.5">
                        <StatusBadge
                          label={app.status}
                          variant={STATUS_BADGE_COLORS[app.status] || 'slate'}
                        />
                        <select
                          value={app.status}
                          onChange={(e) => handleStatusChange(app.id, e.target.value)}
                          className="rounded-lg border border-slate-200 px-2 py-1 text-xs bg-white"
                        >
                          {STATUSES.map((s) => (
                            <option key={s} value={s}>{s}</option>
                          ))}
                        </select>
                      </div>
                    </td>
                    <td className="py-3 pr-4 text-xs text-slate-600 max-w-xs">
                      {app.personal_notes || '—'}
                    </td>
                    <td className="py-3">
                      <button
                        type="button"
                        onClick={() => handleDeleteApp(app.id)}
                        className="rounded-lg p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                        aria-label="Delete application"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Saved Jobs */}
      <div className="card-surface p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <Bookmark className="h-4 w-4 text-violet-600" />
          Saved Jobs ({savedJobs.length})
        </h2>
        {savedJobs.length === 0 ? (
          <p className="text-sm text-slate-500">No saved jobs yet. Bookmark listings from Find Jobs.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {savedJobs.map((s) => (
              <div key={s.id} className="rounded-xl border border-slate-200 p-4 flex flex-col justify-between gap-3">
                <div>
                  <p className="font-bold text-slate-900">{s.job.title}</p>
                  <p className="text-xs text-slate-600">
                    {s.job.company_name} · {s.job.work_mode} · Source: {s.job.source_name}
                  </p>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => handleConvertSaved(s)}
                    className="btn-secondary !text-xs !py-1.5"
                  >
                    Mark as Applied
                  </button>
                  <div className="flex items-center gap-2">
                    <a
                      href={s.job.original_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs font-semibold text-blue-600 hover:underline"
                    >
                      Apply Link →
                    </a>
                    <button
                      type="button"
                      onClick={() => handleRemoveSaved(s.id)}
                      className="text-xs text-rose-600 hover:underline"
                    >
                      Remove
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
