import { useEffect, useState } from 'react'
import { Building2, ExternalLink, Info, MapPin } from 'lucide-react'
import { companiesService, getApiErrorMessage } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge from '../components/common/StatusBadge'

export default function CompaniesPage() {
  const [companies, setCompanies] = useState([])
  const [branchFilter, setBranchFilter] = useState('')
  const [countryFilter, setCountryFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadCompanies = async (e) => {
    if (e) e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const data = await companiesService.recommendations({
        branch: branchFilter || undefined,
        country: countryFilter || undefined,
      })
      setCompanies(data || [])
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to load company recommendations.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCompanies()
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Recommended Companies</h1>
        <p className="text-sm text-slate-600">
          Employers aligned with your academic branch, skills, and target regions.
        </p>
      </div>

      <div className="rounded-xl border border-blue-200 bg-blue-50 px-4 py-3 text-xs text-blue-900 flex items-start gap-2.5">
        <Info className="h-4 w-4 shrink-0 text-blue-600 mt-0.5" />
        <span>
          <strong>Distinction Notice:</strong> Company cards below are general employer recommendations based on branch and skill fit—they are <strong>not</strong> claims of active job vacancies unless verified open vacancies from external job APIs are listed inside the card.
        </span>
      </div>

      <form onSubmit={loadCompanies} className="card-surface p-4 grid grid-cols-1 sm:grid-cols-3 gap-3">
        <input
          value={branchFilter}
          onChange={(e) => setBranchFilter(e.target.value)}
          placeholder="Filter by branch (e.g., Artificial Intelligence)"
          className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm"
        />
        <input
          value={countryFilter}
          onChange={(e) => setCountryFilter(e.target.value)}
          placeholder="Filter by country (e.g., India, United States)"
          className="rounded-xl border border-slate-200 px-3.5 py-2 text-sm"
        />
        <button type="submit" className="btn-primary">
          Update Company Recommendations
        </button>
      </form>

      <ErrorBanner message={error} onRetry={loadCompanies} />

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-52 rounded-2xl bg-slate-200/70 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {companies.map((comp) => (
            <div key={comp.id} className="card-surface p-6 flex flex-col justify-between gap-4">
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <Building2 className="h-5 w-5 text-blue-600" />
                      <h2 className="text-lg font-bold text-slate-900">{comp.name}</h2>
                    </div>
                    <p className="mt-1 text-xs font-medium text-slate-500">{comp.industry}</p>
                  </div>
                  <StatusBadge label={`${comp.relevance_score}% Fit`} variant="violet" />
                </div>

                <p className="mt-3 text-sm text-slate-600">{comp.description}</p>

                <div className="mt-3 flex items-center gap-1.5 text-xs text-slate-500">
                  <MapPin className="h-3.5 w-3.5" />
                  <span>Hiring regions: {(comp.regions_hiring || []).join(', ')}</span>
                </div>

                <div className="mt-3">
                  <p className="text-xs font-bold text-slate-800 mb-1">Relevant Roles:</p>
                  <div className="flex flex-wrap gap-1.5">
                    {(comp.relevant_roles || []).map((r) => (
                      <span key={r} className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs text-slate-700">
                        {r}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="mt-3">
                  <p className="text-xs font-bold text-slate-800 mb-1">Commonly Relevant Skills:</p>
                  <div className="flex flex-wrap gap-1.5">
                    {(comp.common_skills || []).map((s) => (
                      <span key={s} className="rounded-lg bg-blue-50 px-2.5 py-1 text-xs font-medium text-blue-700">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="mt-3 text-xs text-slate-600">
                  {comp.relevance_reasons?.map((reason, idx) => (
                    <p key={idx}>• {reason}</p>
                  ))}
                </div>

                {comp.verified_open_vacancies?.length > 0 ? (
                  <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50/70 p-3">
                    <p className="text-xs font-bold text-emerald-800 mb-1.5">
                      Verified Open Vacancies Found ({comp.verified_open_vacancies.length}):
                    </p>
                    <ul className="space-y-1 text-xs">
                      {comp.verified_open_vacancies.map((v) => (
                        <li key={v.id} className="flex items-center justify-between gap-2">
                          <span className="font-medium text-slate-800 truncate">{v.title}</span>
                          <a
                            href={v.original_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-600 font-semibold shrink-0 hover:underline"
                          >
                            Apply ({v.source_name}) →
                          </a>
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : (
                  <p className="mt-4 text-[11px] text-slate-400 italic">
                    No cached open vacancies from job APIs for this employer yet. Check their official careers page directly.
                  </p>
                )}
              </div>

              <div className="border-t border-slate-100 pt-3 flex justify-end">
                <a
                  href={comp.official_careers_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-secondary !text-xs !py-1.5"
                >
                  Official Careers Page
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
