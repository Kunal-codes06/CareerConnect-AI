import { useEffect, useState } from 'react'
import { BookOpen, ExternalLink, Target } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { getApiErrorMessage, skillGapService } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge from '../components/common/StatusBadge'

export default function SkillGapPage() {
  const { user } = useAuth()
  const [targetRole, setTargetRole] = useState('AI and Machine Learning Engineer')
  const [aiConsent, setAiConsent] = useState(Boolean(user?.ai_processing_consent))
  const [report, setReport] = useState(null)
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadReports() {
      try {
        const list = await skillGapService.reports()
        setHistory(list || [])
        if (list?.length > 0) setReport(list[0])
      } catch (err) {
        setError(getApiErrorMessage(err, 'Failed to load skill gap reports.'))
      }
    }
    loadReports()
  }, [])

  const handleGenerate = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const created = await skillGapService.analyze({
        target_role: targetRole,
        ai_consent: aiConsent,
      })
      setReport(created)
      setHistory((prev) => [created, ...prev])
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to generate skill gap roadmap.'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">Skill Gap Analysis & Career Roadmap</h1>
        <p className="text-sm text-slate-600">
          Compares your profile skills against real retrieved job descriptions and builds a 7 / 30 / 60 / 90-day plan with reliable resources.
        </p>
      </div>

      <form onSubmit={handleGenerate} className="card-surface p-5 space-y-3">
        <div className="flex flex-wrap gap-3 items-center">
          <input
            required
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value)}
            placeholder="Target role (e.g., Backend Developer, Data Scientist, ML Engineer)"
            className="flex-1 min-w-[240px] rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm"
          />
          <button type="submit" disabled={loading} className="btn-primary">
            <Target className="h-4 w-4" />
            {loading ? 'Generating Roadmap...' : 'Analyze Skill Gap'}
          </button>
        </div>
        <label className="flex items-center gap-2 text-xs text-slate-600 cursor-pointer">
          <input
            type="checkbox"
            checked={aiConsent}
            onChange={(e) => setAiConsent(e.target.checked)}
            className="rounded border-slate-300 text-blue-600"
          />
          <span>Use Google Gemini AI to tailor roadmap steps (requires consent; uses local deterministic roadmap if unchecked)</span>
        </label>
      </form>

      <ErrorBanner message={error} />

      {report && (
        <div className="space-y-6">
          <div className="card-surface p-6 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-slate-900">Target Role: {report.target_role}</h2>
              <p className="text-xs text-slate-500">
                Grounded in {report.jobs_analyzed_count} retrieved job description(s) · Engine: {report.ai_provider_used}
              </p>
            </div>
            {history.length > 1 && (
              <select
                value={report.id}
                onChange={(e) => {
                  const found = history.find((h) => h.id === Number(e.target.value))
                  if (found) setReport(found)
                }}
                className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs bg-white"
              >
                {history.map((h) => (
                  <option key={h.id} value={h.id}>
                    {h.target_role} ({new Date(h.created_at).toLocaleDateString()})
                  </option>
                ))}
              </select>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="card-surface p-5">
              <h3 className="text-sm font-bold text-emerald-700 mb-2">Skills Already Possessed</h3>
              <div className="flex flex-wrap gap-1.5">
                {report.possessed_skills?.length > 0
                  ? report.possessed_skills.map((s) => <StatusBadge key={s} label={s} variant="green" />)
                  : <p className="text-xs text-slate-500">Add skills in My Profile to match.</p>}
              </div>
            </div>

            <div className="card-surface p-5">
              <h3 className="text-sm font-bold text-rose-700 mb-2">Missing Technical Skills & Languages</h3>
              <div className="flex flex-wrap gap-1.5">
                {[...(report.recommended_languages || []), ...(report.missing_technical_skills || [])].map((s) => (
                  <StatusBadge key={s} label={s} variant="red" />
                ))}
              </div>
            </div>

            <div className="card-surface p-5">
              <h3 className="text-sm font-bold text-amber-700 mb-2">Missing Frameworks & Tools</h3>
              <div className="flex flex-wrap gap-1.5">
                {[...(report.missing_frameworks || []), ...(report.missing_tools || [])].map((s) => (
                  <StatusBadge key={s} label={s} variant="amber" />
                ))}
              </div>
            </div>
          </div>

          <div className="card-surface p-6">
            <h3 className="text-base font-bold text-slate-900 mb-2">Learning Priorities</h3>
            <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
              {report.learning_priorities?.map((p, i) => <li key={i}>{p}</li>)}
            </ul>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {[
              { title: '7-Day Starter Plan', items: report.roadmap_7_day, badge: 'blue' },
              { title: '30-Day Learning Roadmap', items: report.roadmap_30_day, badge: 'violet' },
              { title: '60-Day Improvement Plan', items: report.roadmap_60_day, badge: 'green' },
              { title: '90-Day Career Roadmap', items: report.roadmap_90_day, badge: 'slate' },
            ].map((block) => (
              <div key={block.title} className="card-surface p-6">
                <StatusBadge label={block.title} variant={block.badge} />
                <ul className="mt-3 list-disc pl-4 space-y-2 text-sm text-slate-700">
                  {block.items?.map((step, i) => <li key={i}>{step}</li>)}
                </ul>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-slate-900 mb-3">Recommended Portfolio Projects</h3>
              <ul className="list-disc pl-4 space-y-2 text-sm text-slate-700">
                {report.recommended_projects?.map((p, i) => <li key={i}>{p}</li>)}
              </ul>
            </div>

            <div className="card-surface p-6">
              <h3 className="text-base font-bold text-slate-900 mb-3 flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-blue-600" />
                Verified Learning Resources
              </h3>
              <div className="space-y-2.5">
                {report.learning_resources?.map((res, i) => (
                  <a
                    key={i}
                    href={res.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center justify-between rounded-xl border border-slate-200 p-3 hover:bg-slate-50 text-xs"
                  >
                    <div>
                      <p className="font-bold text-slate-900">{res.title}</p>
                      <p className="text-slate-500">{res.provider} · {res.skill_area}</p>
                    </div>
                    <ExternalLink className="h-4 w-4 text-blue-600 shrink-0" />
                  </a>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
