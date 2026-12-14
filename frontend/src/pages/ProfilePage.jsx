import { useEffect, useState } from 'react'
import { Plus, Save, Trash2 } from 'lucide-react'
import { getApiErrorMessage, profileService } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'

const DEFAULT_BRANCHES = [
  'Computer Science Engineering',
  'Artificial Intelligence and Machine Learning',
  'Information Technology',
  'Electronics and Communication',
  'Electrical Engineering',
  'Mechanical Engineering',
  'Civil Engineering',
  'Chemical Engineering',
  'Biotechnology',
  'BCA',
  'MCA',
  'BBA',
  'B.Com',
  'Other',
]

const SKILL_CATEGORY_LABELS = [
  { value: 'programming_language', label: 'Programming Language' },
  { value: 'technical_skill', label: 'Technical Skill' },
  { value: 'framework', label: 'Framework / Library' },
  { value: 'database', label: 'Database' },
  { value: 'tool', label: 'Tool / Platform' },
  { value: 'soft_skill', label: 'Soft Skill' },
]

export default function ProfilePage() {
  const [form, setForm] = useState(null)
  const [branches, setBranches] = useState(DEFAULT_BRANCHES)
  const [newSkill, setNewSkill] = useState({ category: 'programming_language', name: '', proficiency: 'Intermediate' })
  const [targetRoleInput, setTargetRoleInput] = useState('')
  const [preferredCountryInput, setPreferredCountryInput] = useState('')
  const [preferredCityInput, setPreferredCityInput] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [savedNotice, setSavedNotice] = useState('')

  useEffect(() => {
    async function load() {
      setLoading(true)
      try {
        const [meta, prof] = await Promise.all([
          profileService.getMetadata(),
          profileService.get(),
        ])
        if (meta?.branches?.length) setBranches(meta.branches)
        setForm({
          full_name: prof.full_name || '',
          email: prof.email || '',
          country: prof.country || '',
          state: prof.state || '',
          city: prof.city || '',
          college_name: prof.college_name || '',
          degree: prof.degree || '',
          branch: prof.branch || '',
          current_semester: prof.current_semester || '',
          graduation_year: prof.graduation_year || '',
          cgpa_or_percentage: prof.cgpa_or_percentage || '',
          experience_level: prof.experience_level || 'Fresher',
          years_of_experience: prof.years_of_experience ?? 0,
          work_authorization: prof.work_authorization || '',
          bio: prof.bio || '',
          skills: prof.skills || [],
          career_preferences: {
            employment_types: prof.career_preferences?.employment_types || ['Internship', 'Full-time'],
            work_modes: prof.career_preferences?.work_modes || ['Remote', 'Hybrid', 'Onsite'],
            preferred_countries: prof.career_preferences?.preferred_countries || ['India'],
            preferred_cities: prof.career_preferences?.preferred_cities || [],
            target_roles: prof.career_preferences?.target_roles || [],
            expected_salary: prof.career_preferences?.expected_salary || '',
          },
          profile_completion_percentage: prof.profile_completion_percentage || 0,
        })
      } catch (err) {
        setError(getApiErrorMessage(err, 'Unable to load profile.'))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const togglePrefList = (key, value) => {
    setForm((prev) => {
      const current = prev.career_preferences[key] || []
      const exists = current.includes(value)
      const next = exists ? current.filter((v) => v !== value) : [...current, value]
      return {
        ...prev,
        career_preferences: { ...prev.career_preferences, [key]: next },
      }
    })
  }

  const addArrayItem = (key, val, clearFn) => {
    const clean = val.trim()
    if (!clean) return
    setForm((prev) => {
      const list = prev.career_preferences[key] || []
      if (list.includes(clean)) return prev
      return {
        ...prev,
        career_preferences: { ...prev.career_preferences, [key]: [...list, clean] },
      }
    })
    clearFn('')
  }

  const removeArrayItem = (key, val) => {
    setForm((prev) => ({
      ...prev,
      career_preferences: {
        ...prev.career_preferences,
        [key]: (prev.career_preferences[key] || []).filter((i) => i !== val),
      },
    }))
  }

  const addSkill = () => {
    const name = newSkill.name.trim()
    if (!name) return
    setForm((prev) => ({
      ...prev,
      skills: [...prev.skills, { ...newSkill, name }],
    }))
    setNewSkill((s) => ({ ...s, name: '' }))
  }

  const removeSkill = (idx) => {
    setForm((prev) => ({
      ...prev,
      skills: prev.skills.filter((_, i) => i !== idx),
    }))
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setError('')
    setSavedNotice('')
    setSaving(true)
    try {
      const payload = {
        ...form,
        current_semester: form.current_semester ? Number(form.current_semester) : null,
        graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
        years_of_experience: Number(form.years_of_experience || 0),
        career_preferences: {
          ...form.career_preferences,
          expected_salary: form.career_preferences.expected_salary || null,
        },
      }
      const updated = await profileService.update(payload)
      setForm((prev) => ({
        ...prev,
        profile_completion_percentage: updated.profile_completion_percentage,
        skills: updated.skills,
      }))
      setSavedNotice('Profile saved successfully.')
    } catch (err) {
      setError(getApiErrorMessage(err, 'Failed to save profile.'))
    } finally {
      setSaving(false)
    }
  }

  if (loading || !form) {
    return <div className="h-64 rounded-2xl bg-slate-200/70 animate-pulse" />
  }

  return (
    <form onSubmit={handleSave} className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">My Student & Career Profile</h1>
          <p className="text-sm text-slate-600">
            Used for transparent match scoring, eligibility checks, and personalized roadmaps ({form.profile_completion_percentage}% complete).
          </p>
        </div>
        <button type="submit" disabled={saving} className="btn-primary">
          <Save className="h-4 w-4" />
          {saving ? 'Saving...' : 'Save Profile'}
        </button>
      </div>

      <ErrorBanner message={error} />
      {savedNotice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800">
          {savedNotice}
        </div>
      )}

      {/* Personal Information */}
      <div className="card-surface p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4">Personal Information</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
            <input
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Email *</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Country</label>
            <input
              value={form.country}
              placeholder="e.g., India"
              onChange={(e) => setForm({ ...form, country: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">State</label>
            <input
              value={form.state}
              placeholder="e.g., Karnataka"
              onChange={(e) => setForm({ ...form, state: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">City</label>
            <input
              value={form.city}
              placeholder="e.g., Bengaluru"
              onChange={(e) => setForm({ ...form, city: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Work Authorization</label>
            <input
              value={form.work_authorization}
              placeholder="e.g., Authorized to work in India"
              onChange={(e) => setForm({ ...form, work_authorization: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>
      </div>

      {/* Educational & Experience Info */}
      <div className="card-surface p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4">Education & Experience</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">College / University</label>
            <input
              value={form.college_name}
              placeholder="Institution name"
              onChange={(e) => setForm({ ...form, college_name: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Degree</label>
            <input
              value={form.degree}
              placeholder="e.g., B.Tech, BCA, M.Sc"
              onChange={(e) => setForm({ ...form, degree: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Branch / Stream</label>
            <select
              value={form.branch}
              onChange={(e) => setForm({ ...form, branch: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="">Select branch</option>
              {branches.map((b) => (
                <option key={b} value={b}>{b}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Current Semester</label>
            <input
              type="number"
              min="1"
              max="12"
              value={form.current_semester}
              onChange={(e) => setForm({ ...form, current_semester: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Graduation Year</label>
            <input
              type="number"
              min="1990"
              max="2035"
              value={form.graduation_year}
              onChange={(e) => setForm({ ...form, graduation_year: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">CGPA or Percentage</label>
            <input
              value={form.cgpa_or_percentage}
              placeholder="e.g., 8.4 CGPA or 82%"
              onChange={(e) => setForm({ ...form, cgpa_or_percentage: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Experience Level</label>
            <select
              value={form.experience_level}
              onChange={(e) => setForm({ ...form, experience_level: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="Fresher">Fresher</option>
              <option value="Experienced">Experienced</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Years of Experience</label>
            <input
              type="number"
              step="0.5"
              min="0"
              max="50"
              value={form.years_of_experience}
              onChange={(e) => setForm({ ...form, years_of_experience: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>
      </div>

      {/* Skills Manager */}
      <div className="card-surface p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4">Skills & Technical Stack</h2>
        <div className="flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-[180px]">
            <label className="block text-xs font-semibold text-slate-700 mb-1">Category</label>
            <select
              value={newSkill.category}
              onChange={(e) => setNewSkill({ ...newSkill, category: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              {SKILL_CATEGORY_LABELS.map((c) => (
                <option key={c.value} value={c.value}>{c.label}</option>
              ))}
            </select>
          </div>
          <div className="flex-1 min-w-[180px]">
            <label className="block text-xs font-semibold text-slate-700 mb-1">Skill Name</label>
            <input
              value={newSkill.name}
              onChange={(e) => setNewSkill({ ...newSkill, name: e.target.value })}
              placeholder="e.g., Python, React, PostgreSQL"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Proficiency</label>
            <select
              value={newSkill.proficiency}
              onChange={(e) => setNewSkill({ ...newSkill, proficiency: e.target.value })}
              className="rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white"
            >
              <option value="Beginner">Beginner</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
          </div>
          <button type="button" onClick={addSkill} className="btn-secondary">
            <Plus className="h-4 w-4" />
            Add Skill
          </button>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {form.skills.length === 0 && (
            <p className="text-xs text-slate-500">No skills added yet.</p>
          )}
          {form.skills.map((sk, idx) => (
            <span
              key={`${sk.category}-${sk.name}-${idx}`}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-800"
            >
              <span className="text-[10px] uppercase tracking-wider text-blue-600 font-bold">
                {sk.category.replace('_', ' ')}
              </span>
              <span>{sk.name}</span>
              <button
                type="button"
                onClick={() => removeSkill(idx)}
                className="text-slate-400 hover:text-rose-600"
                aria-label={`Remove ${sk.name}`}
              >
                <Trash2 className="h-3.5 w-3.5" />
              </button>
            </span>
          ))}
        </div>
      </div>

      {/* Career Preferences */}
      <div className="card-surface p-6 space-y-5">
        <h2 className="text-base font-bold text-slate-900">Career Preferences</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <p className="text-xs font-semibold text-slate-700 mb-2">Opportunity Types</p>
            <div className="flex flex-wrap gap-2">
              {['Internship', 'Full-time', 'Part-time'].map((t) => {
                const active = form.career_preferences.employment_types.includes(t)
                return (
                  <button
                    key={t}
                    type="button"
                    onClick={() => togglePrefList('employment_types', t)}
                    className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold border transition-colors ${
                      active
                        ? 'bg-blue-600 text-white border-blue-600'
                        : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                    }`}
                  >
                    {t}
                  </button>
                )
              })}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-700 mb-2">Preferred Work Modes</p>
            <div className="flex flex-wrap gap-2">
              {['Remote', 'Hybrid', 'Onsite'].map((m) => {
                const active = form.career_preferences.work_modes.includes(m)
                return (
                  <button
                    key={m}
                    type="button"
                    onClick={() => togglePrefList('work_modes', m)}
                    className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold border transition-colors ${
                      active
                        ? 'bg-violet-600 text-white border-violet-600'
                        : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                    }`}
                  >
                    {m}
                  </button>
                )
              })}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Target Roles</label>
            <div className="flex gap-2">
              <input
                value={targetRoleInput}
                onChange={(e) => setTargetRoleInput(e.target.value)}
                placeholder="e.g., ML Engineer"
                className="flex-1 rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
              <button
                type="button"
                onClick={() => addArrayItem('target_roles', targetRoleInput, setTargetRoleInput)}
                className="btn-secondary !px-3"
              >
                Add
              </button>
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {form.career_preferences.target_roles.map((r) => (
                <span key={r} className="inline-flex items-center gap-1 rounded-lg bg-blue-50 px-2.5 py-1 text-xs font-medium text-blue-700">
                  {r}
                  <button type="button" onClick={() => removeArrayItem('target_roles', r)}>×</button>
                </span>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Countries</label>
            <div className="flex gap-2">
              <input
                value={preferredCountryInput}
                onChange={(e) => setPreferredCountryInput(e.target.value)}
                placeholder="e.g., India, Germany, US"
                className="flex-1 rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
              <button
                type="button"
                onClick={() => addArrayItem('preferred_countries', preferredCountryInput, setPreferredCountryInput)}
                className="btn-secondary !px-3"
              >
                Add
              </button>
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {form.career_preferences.preferred_countries.map((c) => (
                <span key={c} className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                  {c}
                  <button type="button" onClick={() => removeArrayItem('preferred_countries', c)}>×</button>
                </span>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Preferred Cities</label>
            <div className="flex gap-2">
              <input
                value={preferredCityInput}
                onChange={(e) => setPreferredCityInput(e.target.value)}
                placeholder="e.g., Bengaluru, Pune"
                className="flex-1 rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
              <button
                type="button"
                onClick={() => addArrayItem('preferred_cities', preferredCityInput, setPreferredCityInput)}
                className="btn-secondary !px-3"
              >
                Add
              </button>
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {form.career_preferences.preferred_cities.map((c) => (
                <span key={c} className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                  {c}
                  <button type="button" onClick={() => removeArrayItem('preferred_cities', c)}>×</button>
                </span>
              ))}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Expected Salary / Stipend (Optional)
            </label>
            <input
              value={form.career_preferences.expected_salary || ''}
              onChange={(e) =>
                setForm({
                  ...form,
                  career_preferences: { ...form.career_preferences, expected_salary: e.target.value },
                })
              }
              placeholder="e.g., 8-12 LPA or $70k+"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Short Career Summary</label>
            <input
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              placeholder="Brief highlight of your interests and projects"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
            />
          </div>
        </div>
      </div>
    </form>
  )
}
