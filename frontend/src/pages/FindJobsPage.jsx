import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  CheckCircle2,
  Compass,
  Filter,
  Globe2,
  RefreshCw,
  Search,
  ShieldCheck,
  X,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import {
  applicationsService,
  getApiErrorMessage,
  jobsService,
} from '../services/api'
import EmptyState from '../components/common/EmptyState'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge, { getEligibilityVariant } from '../components/common/StatusBadge'
import JobCard from '../components/jobs/JobCard'

export default function FindJobsPage({ publicMode = false }) {
  const { isAuthenticated } = useAuth()
  const navigate = useNavigate()

  const [query, setQuery] = useState('')
  const [country, setCountry] = useState('')
  const [city, setCity] = useState('')
  const [workMode, setWorkMode] = useState('All')
  const [employmentType, setEmploymentType] = useState('All')
  const [category, setCategory] = useState('All')
  const [categories, setCategories] = useState([])
  const [sourcesStatus, setSourcesStatus] = useState([])

  const [jobs, setJobs] = useState([])
  const [liveStatuses, setLiveStatuses] = useState([])
  const [notice, setNotice] = useState('')
  const [savedIds, setSavedIds] = useState(new Set())

  const [loading, setLoading] = useState(true)
  const [fetchingLive, setFetchingLive] = useState(false)
  const [error, setError] = useState('')
  const [actionToast, setActionToast] = useState('')

  const [eligibilityModal, setEligibilityModal] = useState(null)
  const [eligibilityLoading, setEligibilityLoading] = useState(false)

  const loadInitial = async () => {
    setLoading(true)
    setError('')
    try {
      const [srcRes, jobsRes] = await Promise.all([
        jobsService.getSourcesStatus(),
        jobsService.list({ limit: 40 }),
      ])
      setSourcesStatus(srcRes.sources || [])
      setCategories(srcRes.categories || [])
      setJobs(jobsRes.jobs || [])
      setNotice(jobsRes.notice || '')

      if (isAuthenticated) {
        const saved = await applicationsService.listSaved()
        setSavedIds(new Set(saved.map((s) => s.job_id)))
      }
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to load job listings.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadInitial()
  }, [isAuthenticated])

  const handleFilterSearch = async (e) => {
    if (e) e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const res = await jobsService.list({
        query,
        country: country || undefined,
        city: city || undefined,
        work_mode: workMode,
        employment_type: employmentType,
        category,
        limit: 40,
      })
      setJobs(res.jobs || [])
      setNotice(res.notice || '')
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to filter jobs.'))
    } finally {
      setLoading(false)
    }
  }

  const handleDiscoverLive = async () => {
    setFetchingLive(true)
    setError('')
    setNotice('Fetching live vacancies from Adzuna, Remotive, Arbeitnow, Greenhouse, and Lever... (may take 15–45s if server was idle)')
    try {
      const res = await jobsService.discover({
        query: query.trim(),
        country: country || null,
        city: city || null,
        work_mode: workMode === 'All' ? null : workMode,
        employment_type: employmentType === 'All' ? null : employmentType,
        category: category === 'All' ? null : category,
        refresh_live: true,
        limit: 40,
      })
      setJobs(res.jobs || [])
      setLiveStatuses(res.source_statuses || [])
      setNotice(res.notice || '')
    } catch (err) {
      setNotice('')
      setError(getApiErrorMessage(err, 'Live job discovery failed.'))
    } finally {
      setFetchingLive(false)
    }
  }

  const handleSaveJob = async (job) => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    try {
      await applicationsService.saveJob({ job_id: job.id })
      setSavedIds((prev) => new Set([...prev, job.id]))
      setActionToast(`Saved "${job.title}" to your bookmarks.`)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not save job.'))
    }
  }

  const handleTrackApplication = async (job) => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    try {
      await applicationsService.create({
        job_id: job.id,
        company_name: job.company_name,
        job_role: job.title,
        job_link: job.original_url,
        status: 'Applied',
        application_date: new Date().toISOString().slice(0, 10),
      })
      setActionToast(`Recorded "${job.title}" in Application Tracker.`)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not track application.'))
    }
  }

  const handleCheckEligibility = async (job) => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setEligibilityLoading(true)
    setEligibilityModal({ job, result: null })
    try {
      const res = await jobsService.checkEligibility(job.id, false)
      setEligibilityModal({ job, result: res })
    } catch (err) {
      setError(getApiErrorMessage(err, 'Eligibility check failed.'))
      setEligibilityModal(null)
    } finally {
      setEligibilityLoading(false)
    }
  }

  const handleCompareResume = (job) => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    navigate(`/shortlist-analyzer?jobId=${job.id}`)
  }

  return (
    <div className={publicMode ? 'min-h-screen bg-slate-50' : ''}>
      {publicMode && (
        <header className="border-b border-slate-200 bg-white">
          <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
            <Link to="/" className="flex items-center gap-2 font-bold text-navy-950">
              <Compass className="h-5 w-5 text-blue-600" />
              CareerConnect AI
            </Link>
            <div className="flex items-center gap-3">
              <Link to="/login" className="btn-secondary !py-2">Sign In</Link>
              <Link to="/register" className="btn-primary !py-2">Get Started</Link>
            </div>
          </div>
        </header>
      )}

      <div className={publicMode ? 'mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-6' : 'space-y-6'}>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-900">Find Verified Jobs & Internships</h1>
            <p className="text-sm text-slate-600">
              Searches genuine listings across Remotive, Arbeitnow, Greenhouse, Lever, and Adzuna. Missing fields are always marked clearly.
            </p>
          </div>
          <button
            type="button"
            onClick={handleDiscoverLive}
            disabled={fetchingLive}
            className="btn-primary"
          >
            <RefreshCw className={`h-4 w-4 ${fetchingLive ? 'animate-spin' : ''}`} />
            {fetchingLive ? 'Fetching Live Jobs...' : 'Fetch Live Jobs'}
          </button>
        </div>

        {/* Source Configuration Pills */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="font-semibold text-slate-500">Sources:</span>
          {sourcesStatus.map((s) => (
            <span
              key={s.id}
              title={s.setup_hint}
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 font-medium ${
                s.configured
                  ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                  : 'border-amber-200 bg-amber-50 text-amber-700'
              }`}
            >
              <Globe2 className="h-3 w-3" />
              {s.name}: {s.configured ? 'Ready' : 'Needs API Key'}
            </span>
          ))}
        </div>

        {/* Search & Filters */}
        <form onSubmit={handleFilterSearch} className="card-surface p-5 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div className="relative lg:col-span-2">
              <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Role, skill, or company (e.g., Python, ML Intern, React)"
                className="w-full rounded-xl border border-slate-200 pl-10 pr-3.5 py-2.5 text-sm"
              />
            </div>
            <input
              value={country}
              onChange={(e) => setCountry(e.target.value)}
              placeholder="Country (e.g., India, US, Germany)"
              className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm"
            />
            <input
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="City (e.g., Bengaluru, London)"
              className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-center">
            <select
              value={workMode}
              onChange={(e) => setWorkMode(e.target.value)}
              className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="All">All Work Modes</option>
              <option value="Remote">Remote</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Onsite">Onsite</option>
            </select>
            <select
              value={employmentType}
              onChange={(e) => setEmploymentType(e.target.value)}
              className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="All">All Types</option>
              <option value="Internship">Internship</option>
              <option value="Full-time">Full-time</option>
              <option value="Part-time">Part-time</option>
              <option value="Contract">Contract</option>
            </select>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="All">All Categories</option>
              {categories.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <button type="submit" className="btn-secondary w-full">
              <Filter className="h-4 w-4" />
              Apply Filters
            </button>
          </div>
        </form>

        <ErrorBanner message={error} onRetry={handleFilterSearch} />

        {actionToast && (
          <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-semibold text-emerald-800 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4" />
              {actionToast}
            </span>
            <button type="button" onClick={() => setActionToast('')}>×</button>
          </div>
        )}

        {/* Live Fetch Source Report */}
        {liveStatuses.length > 0 && (
          <div className="rounded-xl border border-slate-200 bg-white p-4 text-xs space-y-1.5">
            <p className="font-bold text-slate-800">Latest Live Fetch Report:</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {liveStatuses.map((st) => (
                <div key={st.source} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
                  <span className="font-semibold capitalize">{st.source}</span>
                  <span className="text-slate-600">{st.message}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {notice && !error && (
          <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-xs font-medium text-blue-800">
            {notice}
          </div>
        )}

        {/* Job Results */}
        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-44 rounded-2xl bg-slate-200/70 animate-pulse" />
            ))}
          </div>
        ) : jobs.length === 0 ? (
          <EmptyState
            icon={Globe2}
            title="No verified jobs match yet"
            description="Click 'Fetch Live Jobs' above to query Remotive, Arbeitnow, Greenhouse, Lever, or Adzuna for live openings."
            action={
              <button type="button" onClick={handleDiscoverLive} className="btn-primary">
                Fetch Live Jobs Now
              </button>
            }
          />
        ) : (
          <div className="space-y-4">
            {jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                isSaved={savedIds.has(job.id)}
                onSave={handleSaveJob}
                onTrackApplication={handleTrackApplication}
                onCheckEligibility={handleCheckEligibility}
                onCompareResume={handleCompareResume}
              />
            ))}
          </div>
        )}
      </div>

      {/* Eligibility Inspection Modal */}
      {eligibilityModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4">
          <div className="card-surface max-w-xl w-full p-6 max-h-[90vh] overflow-y-auto">
            <div className="flex items-start justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-blue-600 flex items-center gap-1.5">
                  <ShieldCheck className="h-4 w-4" />
                  Eligibility Analysis
                </p>
                <h3 className="mt-1 text-lg font-bold text-slate-900">
                  {eligibilityModal.job.title}
                </h3>
                <p className="text-xs text-slate-600">{eligibilityModal.job.company_name}</p>
              </div>
              <button
                type="button"
                onClick={() => setEligibilityModal(null)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {eligibilityLoading || !eligibilityModal.result ? (
              <div className="py-10 text-center text-sm text-slate-600">
                Evaluating your academic and skill profile against this listing...
              </div>
            ) : (
              <div className="mt-4 space-y-4 text-sm">
                <div className="flex items-center justify-between">
                  <StatusBadge
                    label={eligibilityModal.result.status}
                    variant={getEligibilityVariant(eligibilityModal.result.status)}
                  />
                  <span className="text-xs text-slate-500">
                    Engine: {eligibilityModal.result.ai_provider_used}
                  </span>
                </div>

                <p className="text-slate-700 leading-relaxed">
                  {eligibilityModal.result.explanation}
                </p>

                {eligibilityModal.result.mandatory_unmet_conditions?.length > 0 && (
                  <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-xs text-rose-800">
                    <p className="font-bold mb-1">Mandatory Unmet Conditions:</p>
                    <ul className="list-disc pl-4 space-y-1">
                      {eligibilityModal.result.mandatory_unmet_conditions.map((m, i) => (
                        <li key={i}>{m}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {eligibilityModal.result.matching_requirements?.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-emerald-700 mb-1">Matching Requirements:</p>
                    <ul className="list-disc pl-4 text-xs text-slate-700 space-y-1">
                      {eligibilityModal.result.matching_requirements.map((m, i) => (
                        <li key={i}>{m}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {eligibilityModal.result.missing_requirements?.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-amber-700 mb-1">Missing / Unverified Requirements:</p>
                    <ul className="list-disc pl-4 text-xs text-slate-700 space-y-1">
                      {eligibilityModal.result.missing_requirements.map((m, i) => (
                        <li key={i}>{m}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {eligibilityModal.result.suggested_actions?.length > 0 && (
                  <div className="rounded-xl bg-slate-50 p-3 text-xs text-slate-700">
                    <p className="font-bold text-slate-900 mb-1">Suggested Next Actions:</p>
                    <ul className="list-disc pl-4 space-y-1">
                      {eligibilityModal.result.suggested_actions.map((a, i) => (
                        <li key={i}>{a}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
