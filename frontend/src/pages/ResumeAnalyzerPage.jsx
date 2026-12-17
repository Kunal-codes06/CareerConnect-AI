import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileSearch,
  ShieldAlert,
  Sparkles,
  Trash2,
  Upload,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import {
  getApiErrorMessage,
  jobsService,
  resumesService,
} from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'
import StatusBadge from '../components/common/StatusBadge'

const MATCH_STATUS_VARIANT = {
  Matched: 'green',
  'Partially Matched': 'amber',
  Missing: 'red',
  'Not Verifiable': 'slate',
}

export default function ResumeAnalyzerPage({ initialTab = 'audit' }) {
  const { user, refreshUser } = useAuth()
  const [searchParams] = useSearchParams()
  const preselectedJobId = searchParams.get('jobId') || ''

  const [activeTab, setActiveTab] = useState(
    preselectedJobId ? 'shortlist' : initialTab
  )
  const [resumes, setResumes] = useState([])
  const [selectedResumeId, setSelectedResumeId] = useState('')
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState(preselectedJobId)
  const [customJobTitle, setCustomJobTitle] = useState('')
  const [customJobDesc, setCustomJobDesc] = useState('')

  const [aiConsent, setAiConsent] = useState(Boolean(user?.ai_processing_consent))
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState('')

  const [generalResult, setGeneralResult] = useState(null)
  const [shortlistResult, setShortlistResult] = useState(null)

  // Editable resume review & export state
  const [approvedSummary, setApprovedSummary] = useState('')
  const [approvedSkillsLine, setApprovedSkillsLine] = useState('')
  const [editedResumeBody, setEditedResumeBody] = useState('')
  const [confirmedTruthfulness, setConfirmedTruthfulness] = useState(false)
  const [exporting, setExporting] = useState(false)

  useEffect(() => {
    setActiveTab(preselectedJobId ? 'shortlist' : initialTab)
  }, [initialTab, preselectedJobId])

  const loadData = async () => {
    try {
      const [resList, jobsRes, pastAnalyses] = await Promise.all([
        resumesService.list(),
        jobsService.list({ limit: 50 }),
        resumesService.listAnalyses(),
      ])
      setResumes(resList || [])
      if (resList?.length > 0 && !selectedResumeId) {
        setSelectedResumeId(String(resList[0].id))
      }
      setJobs(jobsRes.jobs || [])

      const lastGeneral = (pastAnalyses || []).find((a) => a.analysis_type === 'general')
      const lastShortlist = (pastAnalyses || []).find((a) => a.analysis_type === 'shortlist_gap')
      if (lastGeneral) {
        setGeneralResult(lastGeneral)
        setApprovedSummary(lastGeneral.improved_summary_suggestion || '')
      }
      if (lastShortlist) setShortlistResult(lastShortlist)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to load resumes.'))
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  useEffect(() => {
    async function loadResumeText() {
      if (!selectedResumeId) return
      try {
        const res = await resumesService.getText(selectedResumeId)
        setEditedResumeBody(res.extracted_text || '')
      } catch {
        // Ignore preview fetch errors
      }
    }
    loadResumeText()
  }, [selectedResumeId])

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    setUploading(true)
    try {
      const uploaded = await resumesService.upload(file, aiConsent)
      setResumes((prev) => [uploaded, ...prev])
      setSelectedResumeId(String(uploaded.id))
      if (uploaded.parse_status !== 'parsed') {
        setError(uploaded.parse_error || 'Uploaded resume could not be parsed cleanly.')
      }
    } catch (err) {
      setError(getApiErrorMessage(err, 'Resume upload failed.'))
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  const handleDeleteResume = async (id) => {
    try {
      await resumesService.delete(id)
      const next = resumes.filter((r) => r.id !== id)
      setResumes(next)
      if (String(id) === selectedResumeId) {
        setSelectedResumeId(next[0] ? String(next[0].id) : '')
      }
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to delete resume.'))
    }
  }

  const handleRunGeneralAudit = async () => {
    if (!selectedResumeId) {
      setError('Please upload or select a parsed resume first.')
      return
    }
    setError('')
    setAnalyzing(true)
    try {
      const res = await resumesService.analyzeGeneral({
        resume_id: Number(selectedResumeId),
        ai_consent: aiConsent,
      })
      setGeneralResult(res)
      if (res.improved_summary_suggestion) {
        setApprovedSummary(res.improved_summary_suggestion)
      }
    } catch (err) {
      setError(getApiErrorMessage(err, 'Resume audit failed.'))
    } finally {
      setAnalyzing(false)
    }
  }

  const handleRunShortlistAnalysis = async (e) => {
    e.preventDefault()
    if (!selectedResumeId) {
      setError('Please upload or select a parsed resume first.')
      return
    }
    if (!selectedJobId && !customJobDesc.trim()) {
      setError('Select a fetched job vacancy or paste a real job description to compare.')
      return
    }
    setError('')
    setAnalyzing(true)
    try {
      const res = await resumesService.analyzeShortlist({
        resume_id: Number(selectedResumeId),
        job_id: selectedJobId ? Number(selectedJobId) : null,
        custom_job_title: customJobTitle || null,
        custom_job_description: selectedJobId ? null : customJobDesc,
        ai_consent: aiConsent,
      })
      setShortlistResult(res)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Shortlist gap analysis failed.'))
    } finally {
      setAnalyzing(false)
    }
  }

  const handleDownloadApproved = async (format) => {
    if (!confirmedTruthfulness) {
      setError('Please confirm that all reviewed edits are factual before downloading.')
      return
    }
    setError('')
    setExporting(true)
    try {
      const blob = await resumesService.exportApproved({
        resume_id: Number(selectedResumeId),
        approved_summary: approvedSummary || 'Candidate Summary',
        approved_skills_line: approvedSkillsLine,
        approved_improvements: [],
        edited_resume_body: editedResumeBody,
        user_confirmed_truthfulness: true,
        format,
      })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `CareerConnect_Approved_Resume.${format}`
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Resume export failed.'))
    } finally {
      setExporting(false)
    }
  }

  const sr = shortlistResult?.shortlist_report

  return (
    <div className="space-y-6">
      {/* Header & Mode Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">
            {activeTab === 'shortlist'
              ? 'Why Am I Not Getting Shortlisted?'
              : 'AI Resume Analyzer & Shortlist Diagnostics'}
          </h1>
          <p className="text-sm text-slate-600">
            Upload PDF or DOCX resumes privately, audit quality, compare against real job descriptions, and review editable improvements.
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1">
          <button
            type="button"
            onClick={() => setActiveTab('audit')}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition-colors ${
              activeTab === 'audit'
                ? 'bg-navy-950 text-white'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            General Resume Audit
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('shortlist')}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition-colors ${
              activeTab === 'shortlist'
                ? 'bg-violet-600 text-white'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Why Am I Not Getting Shortlisted?
          </button>
        </div>
      </div>

      <ErrorBanner message={error} />

      {/* Resume Upload & Consent Card */}
      <div className="card-surface p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">1. Upload or Select Your Resume</h2>
            <p className="text-xs text-slate-500">
              Stored privately in your account only (PDF or DOCX, max 5 MB). Never publicly accessible.
            </p>
          </div>
          <label className="btn-primary cursor-pointer">
            <Upload className="h-4 w-4" />
            {uploading ? 'Uploading & Parsing...' : 'Upload PDF / DOCX'}
            <input
              type="file"
              accept=".pdf,.docx"
              onChange={handleFileUpload}
              className="hidden"
              disabled={uploading}
            />
          </label>
        </div>

        <label className="flex items-start gap-2.5 rounded-xl border border-blue-200 bg-blue-50/70 p-3 text-xs text-slate-700 cursor-pointer">
          <input
            type="checkbox"
            checked={aiConsent}
            onChange={(e) => setAiConsent(e.target.checked)}
            className="mt-0.5 rounded border-slate-300 text-blue-600"
          />
          <span>
            <strong>AI Processing Consent (Optional):</strong> Allow sending extracted resume text to Google Gemini AI for enhanced analysis. If unchecked (or if no Gemini key is set), CareerConnect AI runs local deterministic analysis without transmitting your resume externally.
          </span>
        </label>

        {resumes.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {resumes.map((r) => (
              <div
                key={r.id}
                onClick={() => setSelectedResumeId(String(r.id))}
                className={`cursor-pointer rounded-xl border p-3.5 flex items-center justify-between gap-3 transition-colors ${
                  String(r.id) === selectedResumeId
                    ? 'border-blue-500 bg-blue-50/60'
                    : 'border-slate-200 hover:bg-slate-50'
                }`}
              >
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-slate-900 truncate">
                    {r.original_filename}
                  </p>
                  <p className="text-xs text-slate-500">
                    {r.file_type.toUpperCase()} · {(r.file_size_bytes / 1024).toFixed(1)} KB · Status: {r.parse_status}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation()
                    handleDeleteResume(r.id)
                  }}
                  className="rounded-lg p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                  aria-label="Delete resume"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-500">No resumes uploaded yet. Upload a PDF or DOCX above.</p>
        )}
      </div>

      {/* TAB 1: GENERAL RESUME AUDIT */}
      {activeTab === 'audit' && (
        <div className="space-y-6">
          <div className="card-surface p-6 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-bold text-slate-900">2. Run Comprehensive Resume Audit</h2>
              <p className="text-xs text-slate-600">
                Evaluates sections, technical skills, projects, impact metrics, and formatting without inventing qualifications.
              </p>
            </div>
            <button
              type="button"
              onClick={handleRunGeneralAudit}
              disabled={analyzing || !selectedResumeId}
              className="btn-primary"
            >
              <FileSearch className="h-4 w-4" />
              {analyzing ? 'Analyzing Resume...' : 'Analyze Selected Resume'}
            </button>
          </div>

          {generalResult && (
            <div className="space-y-6">
              <div className="card-surface p-6 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-xs font-bold uppercase tracking-wider text-blue-600">
                    Resume Quality Score
                  </p>
                  <p className="mt-1 text-3xl font-extrabold text-slate-900">
                    {generalResult.overall_score} / 100
                  </p>
                  <p className="text-xs text-slate-500 mt-1">
                    Engine used: {generalResult.ai_provider_used}
                  </p>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                  {Object.entries(generalResult.section_presence || {}).map(([k, ok]) => (
                    <span
                      key={k}
                      className={`rounded-lg px-2.5 py-1.5 font-medium border ${
                        ok
                          ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                          : 'bg-rose-50 border-rose-200 text-rose-700'
                      }`}
                    >
                      {k.replace(/_/g, ' ')}: {ok ? 'Yes' : 'Missing'}
                    </span>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="card-surface p-6 space-y-3">
                  <h3 className="text-sm font-bold text-emerald-700">Strengths</h3>
                  <ul className="list-disc pl-4 space-y-1.5 text-sm text-slate-700">
                    {generalResult.strengths?.map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                  <h3 className="text-sm font-bold text-amber-700 pt-2">Weaknesses & Missing Sections</h3>
                  <ul className="list-disc pl-4 space-y-1.5 text-sm text-slate-700">
                    {generalResult.weaknesses?.map((w, i) => <li key={i}>{w}</li>)}
                    {generalResult.missing_sections?.map((m, i) => <li key={`m-${i}`}>Missing section: {m}</li>)}
                  </ul>
                </div>

                <div className="card-surface p-6 space-y-3">
                  <h3 className="text-sm font-bold text-blue-700">Actionable Improvements & Projects</h3>
                  <ul className="list-disc pl-4 space-y-1.5 text-sm text-slate-700">
                    {generalResult.improvement_suggestions?.map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                  <h3 className="text-sm font-bold text-violet-700 pt-2">Skill & Project Recommendations</h3>
                  <ul className="list-disc pl-4 space-y-1.5 text-sm text-slate-700">
                    {generalResult.skill_recommendations?.map((s, i) => <li key={i}>{s}</li>)}
                    {generalResult.project_recommendations?.map((p, i) => <li key={`p-${i}`}>{p}</li>)}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: WHY AM I NOT GETTING SHORTLISTED? */}
      {activeTab === 'shortlist' && (
        <div className="space-y-6">
          <form onSubmit={handleRunShortlistAnalysis} className="card-surface p-6 space-y-4">
            <h2 className="text-base font-bold text-slate-900">
              2. Select a Verified Job Vacancy (or Paste a Real Job Description)
            </h2>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Select from Discovered Jobs
              </label>
              <select
                value={selectedJobId}
                onChange={(e) => setSelectedJobId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm bg-white"
              >
                <option value="">-- Or paste a real job description below --</option>
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>
                    {j.title} — {j.company_name} ({j.source_name})
                  </option>
                ))}
              </select>
            </div>

            {!selectedJobId && (
              <div className="space-y-3">
                <input
                  value={customJobTitle}
                  onChange={(e) => setCustomJobTitle(e.target.value)}
                  placeholder="Job Title (e.g., Junior Machine Learning Engineer)"
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-sm"
                />
                <textarea
                  rows={5}
                  value={customJobDesc}
                  onChange={(e) => setCustomJobDesc(e.target.value)}
                  placeholder="Paste the exact job description text from the company's job posting..."
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm"
                />
              </div>
            )}

            <button
              type="submit"
              disabled={analyzing || !selectedResumeId}
              className="btn-accent"
            >
              <Sparkles className="h-4 w-4" />
              {analyzing ? 'Comparing Resume vs Job...' : 'Run Shortlist Gap Analysis'}
            </button>
          </form>

          {sr && (
            <div className="space-y-6">
              {/* Disclaimer */}
              <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900 flex items-start gap-2.5">
                <ShieldAlert className="h-4 w-4 shrink-0 text-amber-600 mt-0.5" />
                <span>{sr.disclaimer}</span>
              </div>

              {/* A. Match Score */}
              <div className="card-surface p-6 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-xs font-bold uppercase tracking-wider text-violet-600">
                    A. Resume vs Job Match Score ({shortlistResult.job_title_context})
                  </p>
                  <p className="mt-1 text-4xl font-extrabold text-navy-950">
                    {sr.resume_vs_job_match_score} / 100
                  </p>
                </div>
                <span className="text-xs text-slate-500">
                  Analysis engine: {shortlistResult.ai_provider_used}
                </span>
              </div>

              {/* Requirement Comparison Table */}
              <div className="card-surface p-6 overflow-x-auto">
                <h3 className="text-base font-bold text-slate-900 mb-3">
                  Requirement-by-Requirement Comparison
                </h3>
                <table className="w-full text-left text-sm border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                      <th className="py-2.5 pr-4">Job Requirement</th>
                      <th className="py-2.5 pr-4">Candidate Evidence</th>
                      <th className="py-2.5">Match Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {sr.requirement_comparison?.map((row, idx) => (
                      <tr key={idx}>
                        <td className="py-3 pr-4 font-medium text-slate-900">{row.job_requirement}</td>
                        <td className="py-3 pr-4 text-slate-600">{row.candidate_evidence}</td>
                        <td className="py-3">
                          <StatusBadge
                            label={row.match_status}
                            variant={MATCH_STATUS_VARIANT[row.match_status] || 'slate'}
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Sections B - J */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="card-surface p-6 space-y-4">
                  <div>
                    <h3 className="text-sm font-bold text-emerald-700">B. Strong Matching Areas</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.strong_matching_areas?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-rose-700">C. Missing Skills</h3>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {sr.missing_skills?.length > 0
                        ? sr.missing_skills.map((s) => <StatusBadge key={s} label={s} variant="red" />)
                        : <span className="text-xs text-slate-500">No major missing skills detected.</span>}
                    </div>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-amber-700">D. Missing Keywords</h3>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {sr.missing_keywords?.length > 0
                        ? sr.missing_keywords.map((k) => <StatusBadge key={k} label={k} variant="amber" />)
                        : <span className="text-xs text-slate-500">Keywords aligned.</span>}
                    </div>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">E. Weak Resume Sections</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.weak_resume_sections?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                </div>

                <div className="card-surface p-6 space-y-4">
                  <div>
                    <h3 className="text-sm font-bold text-rose-700">F. Possible Reasons for Not Being Shortlisted</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.possible_reasons_not_shortlisted?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-blue-700">G. Specific Resume Improvement Suggestions</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.specific_resume_improvement_suggestions?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-violet-700">H. Recommended Projects</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.recommended_projects?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">I. Interview Preparation Topics</h3>
                    <ul className="mt-1.5 list-disc pl-4 text-sm text-slate-700 space-y-1">
                      {sr.interview_preparation_topics?.map((x, i) => <li key={i}>{x}</li>)}
                    </ul>
                  </div>
                </div>
              </div>

              <div className="card-surface p-6">
                <h3 className="text-sm font-bold text-navy-950">J. Step-by-Step Improvement Roadmap</h3>
                <ol className="mt-2 list-decimal pl-5 space-y-1.5 text-sm text-slate-700">
                  {sr.step_by_step_improvement_roadmap?.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ol>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Editable Review & Approved Download Section */}
      {selectedResumeId && (
        <div className="card-surface p-6 space-y-4">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Review & Approve Resume Edits Before Download
              </h2>
              <p className="text-xs text-slate-600">
                CareerConnect AI never silently rewrites your resume. Edit any text below and confirm truthfulness before exporting.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Editable Professional Summary
              </label>
              <textarea
                rows={4}
                value={approvedSummary}
                onChange={(e) => setApprovedSummary(e.target.value)}
                placeholder="Write or refine your factual summary..."
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Verified Skills Line (Only skills you genuinely possess)
              </label>
              <textarea
                rows={4}
                value={approvedSkillsLine}
                onChange={(e) => setApprovedSkillsLine(e.target.value)}
                placeholder="e.g., Python, SQL, FastAPI, React, Docker, Git"
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Editable Resume Body
            </label>
            <textarea
              rows={8}
              value={editedResumeBody}
              onChange={(e) => setEditedResumeBody(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-mono"
            />
          </div>

          <label className="flex items-center gap-2.5 text-xs font-medium text-slate-800 cursor-pointer">
            <input
              type="checkbox"
              checked={confirmedTruthfulness}
              onChange={(e) => setConfirmedTruthfulness(e.target.checked)}
              className="rounded border-slate-300 text-blue-600"
            />
            <span>
              I have reviewed every edit above and confirm that all qualifications, skills, and experiences are truthful and accurate.
            </span>
          </label>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              disabled={!confirmedTruthfulness || exporting}
              onClick={() => handleDownloadApproved('docx')}
              className="btn-primary"
            >
              <Download className="h-4 w-4" />
              Download Approved DOCX
            </button>
            <button
              type="button"
              disabled={!confirmedTruthfulness || exporting}
              onClick={() => handleDownloadApproved('txt')}
              className="btn-secondary"
            >
              <Download className="h-4 w-4" />
              Download Approved TXT
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
