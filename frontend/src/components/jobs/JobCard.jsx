import {
  Bookmark,
  Briefcase,
  Building2,
  Calendar,
  Clock,
  ExternalLink,
  MapPin,
  ShieldCheck,
  Sparkles,
} from 'lucide-react'
import StatusBadge from '../common/StatusBadge'

export default function JobCard({
  job,
  onSave,
  onCheckEligibility,
  onTrackApplication,
  onCompareResume,
  isSaved = false,
  compact = false,
}) {
  const verifiedText = job.last_verified_at
    ? new Date(job.last_verified_at).toLocaleString()
    : 'Unknown'

  return (
    <div className="card-surface p-5 hover:shadow-elevated flex flex-col justify-between gap-4">
      <div>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge label={`Source: ${job.source_name}`} variant="blue" />
              <StatusBadge
                label={job.work_mode || 'Unknown'}
                variant={job.work_mode === 'Remote' ? 'violet' : 'slate'}
              />
              <StatusBadge
                label={job.employment_type || 'Unknown'}
                variant={job.employment_type === 'Internship' ? 'green' : 'slate'}
              />
            </div>
            <h3 className="mt-2.5 text-lg font-bold text-slate-900">{job.title}</h3>
            <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-slate-600">
              <span className="inline-flex items-center gap-1.5 font-medium text-slate-800">
                <Building2 className="h-4 w-4 text-slate-400" />
                {job.company_name}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <MapPin className="h-4 w-4 text-slate-400" />
                {job.location_raw || job.city || job.country || 'Location unknown'}
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Briefcase className="h-4 w-4 text-slate-400" />
                {job.category || 'Other'}
              </span>
            </div>
          </div>

          <div className="text-right text-xs text-slate-500">
            <div className="inline-flex items-center gap-1">
              <Clock className="h-3.5 w-3.5" />
              Verified: {verifiedText}
            </div>
          </div>
        </div>

        {!compact && (
          <p className="mt-3 text-sm text-slate-600 line-clamp-3 leading-relaxed">
            {job.description_plain || 'No detailed description supplied by source.'}
          </p>
        )}

        <div className="mt-3 grid grid-cols-1 sm:grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-xs text-slate-600 border border-slate-100">
          <div>
            <span className="font-semibold text-slate-800">Salary: </span>
            {job.salary_display || 'Not disclosed'}
          </div>
          <div>
            <span className="font-semibold text-slate-800">Deadline: </span>
            {job.application_deadline || 'Not specified'}
          </div>
          <div className="inline-flex items-center gap-1">
            <Calendar className="h-3.5 w-3.5 text-slate-400" />
            <span className="font-semibold text-slate-800">Posted: </span>
            {job.publication_date ? String(job.publication_date).slice(0, 10) : 'Unknown'}
          </div>
        </div>

        {job.required_skills?.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {job.required_skills.slice(0, 10).map((sk) => (
              <span
                key={sk}
                className="rounded-lg bg-blue-50/70 px-2.5 py-1 text-xs font-medium text-blue-800 border border-blue-100"
              >
                {sk}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3">
        <div className="flex flex-wrap items-center gap-2">
          {onCheckEligibility && (
            <button
              type="button"
              onClick={() => onCheckEligibility(job)}
              className="btn-secondary !px-3 !py-1.5 !text-xs"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-blue-600" />
              Check Eligibility
            </button>
          )}
          {onCompareResume && (
            <button
              type="button"
              onClick={() => onCompareResume(job)}
              className="btn-secondary !px-3 !py-1.5 !text-xs"
            >
              <Sparkles className="h-3.5 w-3.5 text-violet-600" />
              Shortlist Check
            </button>
          )}
          {onSave && (
            <button
              type="button"
              onClick={() => onSave(job)}
              className={`btn-secondary !px-3 !py-1.5 !text-xs ${
                isSaved ? '!border-blue-300 !bg-blue-50 !text-blue-700' : ''
              }`}
            >
              <Bookmark className="h-3.5 w-3.5" />
              {isSaved ? 'Saved' : 'Save Job'}
            </button>
          )}
          {onTrackApplication && (
            <button
              type="button"
              onClick={() => onTrackApplication(job)}
              className="btn-secondary !px-3 !py-1.5 !text-xs"
            >
              Track Applied
            </button>
          )}
        </div>

        <a
          href={job.original_url}
          target="_blank"
          rel="noopener noreferrer"
          className="btn-primary !px-3.5 !py-1.5 !text-xs"
        >
          View & Apply on {job.source_name}
          <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>
    </div>
  )
}
