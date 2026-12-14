import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { AlertCircle, ExternalLink, Sparkles } from 'lucide-react'
import { getApiErrorMessage, jobsService } from '../services/api'
import EmptyState from '../components/common/EmptyState'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge, { getEligibilityVariant } from '../components/common/StatusBadge'

export default function RecommendedJobsPage() {
  const navigate = useNavigate()
  const [items, setItems] = useState([])
  const [employmentType, setEmploymentType] = useState('All')
  const [workMode, setWorkMode] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadRecommendations = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await jobsService.recommended({
        employment_type: employmentType,
        work_mode: workMode,
        limit: 25,
      })
      setItems(data || [])
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to compute recommended jobs.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadRecommendations()
  }, [employmentType, workMode])

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Recommended Jobs</h1>
          <p className="text-sm text-slate-600">
            Transparent weighted scoring: Technical Skills (40%), Education (20%), Experience (15%), Role Relevance (15%), Location (10%).
          </p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={employmentType}
            onChange={(e) => setEmploymentType(e.target.value)}
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
          >
            <option value="All">All Types</option>
            <option value="Internship">Internship</option>
            <option value="Full-time">Full-time</option>
          </select>
          <select
            value={workMode}
            onChange={(e) => setWorkMode(e.target.value)}
            className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
          >
            <option value="All">All Modes</option>
            <option value="Remote">Remote</option>
            <option value="Hybrid">Hybrid</option>
            <option value="Onsite">Onsite</option>
          </select>
        </div>
      </div>

      <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-xs text-blue-900 flex items-start gap-2.5">
        <AlertCircle className="h-4 w-4 shrink-0 text-blue-600 mt-0.5" />
        <span>
          <strong>Transparency Notice:</strong> A high match score is <strong>not</strong> a hiring probability or guarantee of selection. Mandatory eligibility gaps are always displayed separately.
        </span>
      </div>

      <ErrorBanner message={error} onRetry={loadRecommendations} />

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-48 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          icon={Sparkles}
          title="No verified jobs to rank yet"
          description="Fetch live openings in Find Jobs first, then return here to inspect transparent match scores."
          action={
            <Link to="/jobs" className="btn-primary">
              Go to Find Jobs
            </Link>
          }
        />
      ) : (
        <div className="space-y-4">
          {items.map((rec) => {
            const b = rec.breakdown
            return (
              <div key={rec.job.id} className="card-surface p-6 space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <StatusBadge label={`Source: ${rec.job.source_name}`} variant="blue" />
                      <StatusBadge
                        label={`Eligibility: ${rec.eligibility.status}`}
                        variant={getEligibilityVariant(rec.eligibility.status)}
                      />
                      <StatusBadge label={rec.job.employment_type} variant="slate" />
                    </div>
                    <h2 className="mt-2 text-lg font-bold text-slate-900">{rec.job.title}</h2>
                    <p className="text-sm text-slate-600">
                      {rec.job.company_name} · {rec.job.location_raw || rec.job.work_mode}
                    </p>
                  </div>

                  <div className="text-right">
                    <div className="inline-flex items-center gap-1.5 rounded-2xl bg-navy-950 px-4 py-2 text-white">
                      <span className="text-xl font-extrabold">{rec.match_score}</span>
                      <span className="text-xs text-slate-300">/ 100</span>
                    </div>
                    <p className="mt-1 text-[11px] text-slate-500">Match Score</p>
                  </div>
                </div>

                {/* Category Score Breakdown */}
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 rounded-xl bg-slate-50 p-3.5 border border-slate-100 text-xs">
                  <div>
                    <p className="text-slate-500">Skills (40%)</p>
                    <p className="mt-0.5 font-bold text-slate-900">{b.technical_skills}/100</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Education (20%)</p>
                    <p className="mt-0.5 font-bold text-slate-900">{b.educational_qualification}/100</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Experience (15%)</p>
                    <p className="mt-0.5 font-bold text-slate-900">{b.experience}/100</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Role Fit (15%)</p>
                    <p className="mt-0.5 font-bold text-slate-900">{b.job_role_relevance}/100</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Location (10%)</p>
                    <p className="mt-0.5 font-bold text-slate-900">{b.location_preference}/100</p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                  <div>
                    <p className="font-bold text-slate-800 mb-1">Why Recommended:</p>
                    <ul className="list-disc pl-4 space-y-1 text-slate-600">
                      {rec.recommendation_reasons.map((r, i) => (
                        <li key={i}>{r}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-bold text-slate-800 mb-1">Missing / Eligibility Notes:</p>
                    {rec.eligibility.mandatory_unmet_conditions?.length > 0 && (
                      <p className="text-rose-700 font-semibold mb-1">
                        Mandatory: {rec.eligibility.mandatory_unmet_conditions.join('; ')}
                      </p>
                    )}
                    {rec.eligibility.missing_requirements?.length > 0 ? (
                      <ul className="list-disc pl-4 space-y-1 text-amber-800">
                        {rec.eligibility.missing_requirements.slice(0, 3).map((m, i) => (
                          <li key={i}>{m}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-emerald-700">No missing requirements detected from available listing data.</p>
                    )}
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
                  <button
                    type="button"
                    onClick={() => navigate(`/shortlist-analyzer?jobId=${rec.job.id}`)}
                    className="btn-secondary !text-xs !py-1.5"
                  >
                    Compare Resume (Shortlist Check)
                  </button>
                  <a
                    href={rec.job.original_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn-primary !text-xs !py-1.5"
                  >
                    View Original Listing
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
