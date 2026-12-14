import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Bookmark,
  Briefcase,
  CheckCircle2,
  ClipboardList,
  FileSearch,
  MessageSquare,
  Search,
  ShieldCheck,
  Sparkles,
  Target,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { dashboardService, getApiErrorMessage } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge, { getEligibilityVariant } from '../components/common/StatusBadge'

export default function DashboardPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadDashboard = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await dashboardService.getSummary()
      setData(res)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to load dashboard data.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-28 rounded-2xl bg-slate-200/70 animate-pulse" />
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return <ErrorBanner message={error} onRetry={loadDashboard} />
  }

  const stats = data?.stats || {}
  const chartData = [
    { name: 'Internships', count: stats.matching_internships || 0 },
    { name: 'Full-Time', count: stats.full_time_opportunities || 0 },
    { name: 'Saved', count: stats.saved_jobs || 0 },
    { name: 'Applied', count: stats.applications_submitted || 0 },
  ]

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="rounded-2xl bg-navy-950 p-6 sm:p-8 text-white shadow-elevated flex flex-col md:flex-row md:items-center md:justify-between gap-6">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-blue-400">
            Personalized Career Workspace
          </p>
          <h1 className="mt-1 text-2xl sm:text-3xl font-extrabold">
            Welcome back, {data?.welcome_name || 'Candidate'}
          </h1>
          <p className="mt-2 text-sm text-slate-300 max-w-2xl">
            All metrics below are computed directly from your profile, uploaded resumes, tracked applications, and verified external job listings.
          </p>
        </div>

        <div className="rounded-2xl bg-navy-900 border border-slate-800 p-4 min-w-[220px]">
          <div className="flex items-center justify-between text-xs font-semibold">
            <span className="text-slate-300">Profile Completion</span>
            <span className="text-blue-400">{data?.profile_completion || 0}%</span>
          </div>
          <div className="mt-2 h-2.5 w-full rounded-full bg-slate-800 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-blue-500 to-violet-500 transition-all"
              style={{ width: `${data?.profile_completion || 0}%` }}
            />
          </div>
          <Link
            to="/profile"
            className="mt-2.5 inline-block text-xs font-semibold text-blue-400 hover:text-blue-300"
          >
            {(data?.profile_completion || 0) < 100 ? 'Complete Profile →' : 'Edit Profile →'}
          </Link>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {[
          { to: '/jobs', label: 'Find Jobs', icon: Search, color: 'text-blue-600 bg-blue-50' },
          { to: '/resume-analyzer', label: 'Analyze Resume', icon: FileSearch, color: 'text-violet-600 bg-violet-50' },
          { to: '/shortlist-analyzer', label: 'Why Not Shortlisted?', icon: ShieldCheck, color: 'text-rose-600 bg-rose-50' },
          { to: '/skill-gap', label: 'Career Roadmap', icon: Target, color: 'text-emerald-600 bg-emerald-50' },
          { to: '/career-advisor', label: 'Ask AI Advisor', icon: MessageSquare, color: 'text-amber-600 bg-amber-50' },
        ].map((action) => {
          const Icon = action.icon
          return (
            <Link
              key={action.to}
              to={action.to}
              className="card-surface p-4 hover:shadow-elevated flex items-center gap-3 group"
            >
              <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${action.color}`}>
                <Icon className="h-5 w-5" />
              </div>
              <span className="text-sm font-semibold text-slate-800 group-hover:text-blue-600">
                {action.label}
              </span>
            </Link>
          )
        })}
      </div>

      {/* Real Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Verified Listings Cached</span>
            <Briefcase className="h-4 w-4 text-blue-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">{stats.verified_jobs_in_db || 0}</p>
          <p className="mt-1 text-xs text-slate-500">
            {stats.matching_internships || 0} internships · {stats.full_time_opportunities || 0} full-time
          </p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Saved Jobs</span>
            <Bookmark className="h-4 w-4 text-violet-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">{stats.saved_jobs || 0}</p>
          <p className="mt-1 text-xs text-slate-500">Bookmarked for review</p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Applications Submitted</span>
            <ClipboardList className="h-4 w-4 text-emerald-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">{stats.applications_submitted || 0}</p>
          <p className="mt-1 text-xs text-slate-500">
            {stats.total_tracked_applications || 0} total tracked
          </p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold">
            <span>Latest Resume Score</span>
            <FileSearch className="h-4 w-4 text-blue-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">
            {data?.latest_resume?.latest_score != null
              ? `${data.latest_resume.latest_score}`
              : '—'}
          </p>
          <p className="mt-1 text-xs text-slate-500 truncate">
            {data?.latest_resume?.filename || 'No resume uploaded yet'}
          </p>
        </div>
      </div>

      {/* Main Analytics + Top Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card-surface p-6">
          <h2 className="text-base font-bold text-slate-900">Opportunity & Activity Snapshot</h2>
          <p className="text-xs text-slate-500 mt-0.5">Live counts from your database</p>
          <div className="mt-4 h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563eb" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-7 card-surface p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">Top Recommended Jobs</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Ranked transparently from verified job listings
              </p>
            </div>
            <Link to="/recommended-jobs" className="text-xs font-semibold text-blue-600 hover:underline">
              View All →
            </Link>
          </div>

          {data?.recommended_jobs?.length > 0 ? (
            <div className="mt-4 space-y-3">
              {data.recommended_jobs.map((item) => (
                <div
                  key={item.job.id}
                  className="rounded-xl border border-slate-200/80 p-3.5 flex flex-wrap items-center justify-between gap-3 hover:bg-slate-50"
                >
                  <div>
                    <p className="text-sm font-bold text-slate-900">{item.job.title}</p>
                    <p className="text-xs text-slate-600">
                      {item.job.company_name} · {item.job.work_mode} · Source: {item.job.source_name}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <StatusBadge
                      label={item.eligibility.status}
                      variant={getEligibilityVariant(item.eligibility.status)}
                    />
                    <span className="rounded-lg bg-blue-50 px-2.5 py-1 text-xs font-bold text-blue-700">
                      {item.match_score}% Match
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-6 rounded-xl border border-dashed border-slate-200 p-6 text-center">
              <Sparkles className="h-6 w-6 text-blue-500 mx-auto" />
              <p className="mt-2 text-sm font-semibold text-slate-800">
                No verified jobs fetched yet
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Go to Find Jobs and fetch live openings to see personalized match scores.
              </p>
              <Link to="/jobs" className="btn-primary mt-3 !text-xs !py-2">
                Fetch Live Jobs
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Row: Skill Gap, Interviews/Deadlines, Activity & Integration Status */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-surface p-6">
          <h2 className="text-base font-bold text-slate-900">Skill Gap Summary</h2>
          {data?.skill_gap_summary ? (
            <div className="mt-3 space-y-3">
              <p className="text-xs text-slate-600">
                Target Role: <span className="font-semibold text-slate-900">{data.skill_gap_summary.target_role}</span>
              </p>
              <div className="flex gap-3 text-xs">
                <span className="rounded-lg bg-emerald-50 px-2.5 py-1 font-semibold text-emerald-700">
                  {data.skill_gap_summary.possessed_count} Possessed
                </span>
                <span className="rounded-lg bg-amber-50 px-2.5 py-1 font-semibold text-amber-700">
                  {data.skill_gap_summary.missing_count} Missing
                </span>
              </div>
              {data.skill_gap_summary.top_missing?.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {data.skill_gap_summary.top_missing.map((sk) => (
                    <span key={sk} className="rounded-lg bg-slate-100 px-2 py-1 text-xs text-slate-700">
                      {sk}
                    </span>
                  ))}
                </div>
              )}
              <Link to="/skill-gap" className="inline-block text-xs font-semibold text-blue-600 hover:underline">
                Open Roadmap →
              </Link>
            </div>
          ) : (
            <p className="mt-3 text-xs text-slate-500">
              No skill gap report generated yet.{' '}
              <Link to="/skill-gap" className="text-blue-600 font-semibold hover:underline">
                Generate your roadmap
              </Link>
              .
            </p>
          )}
        </div>

        <div className="card-surface p-6">
          <h2 className="text-base font-bold text-slate-900">Interviews & Deadlines</h2>
          <div className="mt-3 space-y-2.5">
            {data?.upcoming_interviews?.map((iv) => (
              <div key={iv.id} className="rounded-xl bg-blue-50/70 p-2.5 text-xs">
                <p className="font-semibold text-slate-900">{iv.job_role} — {iv.company_name}</p>
                <p className="text-slate-600">Interview: {iv.date}</p>
              </div>
            ))}
            {data?.upcoming_deadlines?.map((dl) => (
              <div key={dl.job_id} className="rounded-xl bg-amber-50/70 p-2.5 text-xs">
                <p className="font-semibold text-slate-900">{dl.title}</p>
                <p className="text-slate-600">Deadline: {dl.deadline}</p>
              </div>
            ))}
            {!data?.upcoming_interviews?.length && !data?.upcoming_deadlines?.length && (
              <p className="text-xs text-slate-500">
                No scheduled interviews or source-specified deadlines recorded yet.
              </p>
            )}
          </div>
        </div>

        <div className="card-surface p-6">
          <h2 className="text-base font-bold text-slate-900">Recent Activity & APIs</h2>
          <div className="mt-3 space-y-2 text-xs">
            {data?.recent_activity?.length > 0 ? (
              data.recent_activity.map((act, idx) => (
                <div key={idx} className="flex items-start gap-2 text-slate-700">
                  <CheckCircle2 className="h-3.5 w-3.5 text-blue-600 shrink-0 mt-0.5" />
                  <span>{act.label}</span>
                </div>
              ))
            ) : (
              <p className="text-slate-500">No recent activity yet.</p>
            )}
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-500 space-y-1">
            <p>
              Gemini AI:{' '}
              <span className="font-semibold text-slate-800">
                {data?.integrations_status?.gemini_configured ? 'Configured' : 'Local Fallback Active (Add GEMINI_API_KEY)'}
              </span>
            </p>
            <p>
              Adzuna Jobs:{' '}
              <span className="font-semibold text-slate-800">
                {data?.integrations_status?.adzuna_configured ? 'Configured' : 'Not Configured (Remotive/Arbeitnow/ATS Active)'}
              </span>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
