import { Link } from 'react-router-dom'
import {
  ArrowRight,
  BarChart3,
  Briefcase,
  CheckCircle2,
  Compass,
  FileSearch,
  Globe2,
  ShieldCheck,
  Sparkles,
  Target,
} from 'lucide-react'

const FEATURES = [
  {
    icon: Globe2,
    title: 'Verified Global & India Job Discovery',
    description:
      'Searches real listings from Remotive, Arbeitnow, Greenhouse, Lever, and Adzuna with clear source attribution and zero fabricated vacancies.',
  },
  {
    icon: ShieldCheck,
    title: 'Transparent Eligibility & Match Scoring',
    description:
      'Breaks down your 0–100 score across skills (40%), education (20%), experience (15%), role fit (15%), and location (10%) without hiding gaps.',
  },
  {
    icon: FileSearch,
    title: 'Why Am I Not Getting Shortlisted?',
    description:
      'Line-by-line comparison of your PDF/DOCX resume against real job descriptions to surface missing keywords, weak bullets, and concrete fixes.',
  },
  {
    icon: Target,
    title: '7 / 30 / 60 / 90-Day Skill Roadmaps',
    description:
      'Prioritizes missing frameworks, languages, and tools directly from market job descriptions with reliable official learning resources.',
  },
  {
    icon: Sparkles,
    title: 'Grounded AI Career Advisor',
    description:
      'Context-aware guidance powered by Google Gemini (with local fallback) using your academic branch, skills, and authorized resume data.',
  },
  {
    icon: BarChart3,
    title: 'Application & Interview Tracker',
    description:
      'Track saved jobs, submissions, assessments, interviews, and offers with clear analytics—you stay in full control of every application.',
  },
]

const HOW_IT_WORKS = [
  {
    step: '01',
    title: 'Build Your Academic & Skill Profile',
    detail: 'Add your degree, branch, semester/graduation year, technical stack, and India or global preferences.',
  },
  {
    step: '02',
    title: 'Discover & Score Real Vacancies',
    detail: 'Fetch live openings from integrated job boards and inspect transparent match breakdowns and eligibility checks.',
  },
  {
    step: '03',
    title: 'Fix Shortlist Gaps & Follow Roadmap',
    detail: 'Upload your resume, identify missing requirements, review suggested edits safely, and follow a structured learning plan.',
  },
]

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-violet-600 text-white">
              <Compass className="h-5 w-5" />
            </div>
            <span className="text-lg font-extrabold tracking-tight text-navy-950">
              CareerConnect AI
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
            <a href="#features" className="hover:text-navy-950">Features</a>
            <a href="#how-it-works" className="hover:text-navy-950">How It Works</a>
            <a href="#why-us" className="hover:text-navy-950">Why CareerConnect AI</a>
            <Link to="/explore-jobs" className="hover:text-blue-600">Explore Jobs</Link>
          </nav>

          <div className="flex items-center gap-3">
            <Link to="/login" className="btn-secondary !py-2">
              Sign In
            </Link>
            <Link to="/register" className="btn-primary !py-2">
              Get Started
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-navy-950 text-white">
        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8 lg:py-28">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
            <div className="lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-blue-400/30 bg-blue-500/10 px-3.5 py-1.5 text-xs font-semibold text-blue-300">
                <Sparkles className="h-3.5 w-3.5" />
                India & Global Career Intelligence Platform
              </div>
              <h1 className="mt-6 text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl leading-[1.1]">
                Find Your Career. Match Your Skills. Build Your Future.
              </h1>
              <p className="mt-6 max-w-2xl text-lg text-slate-300 leading-relaxed">
                CareerConnect AI helps college students, freshers, and professionals discover genuine job and internship openings, verify eligibility transparently, uncover why resumes aren&apos;t getting shortlisted, and build step-by-step skill roadmaps.
              </p>

              <div className="mt-8 flex flex-wrap items-center gap-4">
                <Link
                  to="/register"
                  className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3.5 text-sm font-semibold text-white shadow-sm hover:bg-blue-500 transition-colors"
                >
                  Get Started Free
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/explore-jobs"
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-navy-900 px-6 py-3.5 text-sm font-semibold text-slate-100 hover:bg-navy-800 transition-colors"
                >
                  <Briefcase className="h-4 w-4 text-violet-400" />
                  Explore Jobs
                </Link>
              </div>

              <div className="mt-8 flex flex-wrap items-center gap-6 text-xs text-slate-400">
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                  No fabricated vacancies
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                  Private encrypted resume storage
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                  Consent-first AI analysis
                </span>
              </div>
            </div>

            {/* Hero Preview Card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-slate-800 bg-navy-900/90 p-6 shadow-elevated">
                <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-blue-400">
                      Transparent Match Breakdown
                    </p>
                    <p className="mt-1 text-base font-bold text-white">
                      Why Am I Not Getting Shortlisted?
                    </p>
                  </div>
                  <span className="rounded-xl bg-violet-500/20 border border-violet-400/30 px-3 py-1 text-xs font-bold text-violet-300">
                    Audit Mode
                  </span>
                </div>

                <div className="mt-5 space-y-3.5 text-sm">
                  {[
                    { label: 'Technical Skills Weight', value: '40%', bar: 'w-4/5 bg-blue-500' },
                    { label: 'Educational Qualification', value: '20%', bar: 'w-3/4 bg-violet-500' },
                    { label: 'Experience Alignment', value: '15%', bar: 'w-3/5 bg-emerald-500' },
                    { label: 'Role & Location Fit', value: '25%', bar: 'w-4/5 bg-sky-400' },
                  ].map((row) => (
                    <div key={row.label}>
                      <div className="flex justify-between text-xs text-slate-300 mb-1">
                        <span>{row.label}</span>
                        <span className="font-semibold text-white">{row.value}</span>
                      </div>
                      <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                        <div className={`h-full rounded-full ${row.bar}`} />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-5 rounded-xl bg-navy-950 border border-slate-800 p-3.5 text-xs text-slate-300 leading-relaxed">
                  Every match card separates mandatory eligibility criteria from weighted overlap scores—so you never waste time applying blind.
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Key Features */}
      <section id="features" className="py-20 bg-slate-50">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <p className="text-xs font-bold uppercase tracking-wider text-blue-600">
              Platform Capabilities
            </p>
            <h2 className="mt-2 text-3xl font-extrabold text-navy-950">
              Built for Real Job Search Decisions
            </h2>
            <p className="mt-3 text-slate-600">
              Every module is engineered around verified external listings, transparent scoring math, and honest resume feedback.
            </p>
          </div>

          <div className="mt-12 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURES.map((feat) => {
              const Icon = feat.icon
              return (
                <div key={feat.title} className="card-surface p-6 hover:shadow-elevated">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="mt-4 text-lg font-bold text-slate-900">{feat.title}</h3>
                  <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                    {feat.description}
                  </p>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20 bg-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto">
            <p className="text-xs font-bold uppercase tracking-wider text-violet-600">
              How It Works
            </p>
            <h2 className="mt-2 text-3xl font-extrabold text-navy-950">
              From Student Profile to Confident Applications
            </h2>
          </div>

          <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-8">
            {HOW_IT_WORKS.map((item) => (
              <div key={item.step} className="rounded-2xl border border-slate-200 p-6 bg-slate-50/60">
                <span className="inline-block rounded-lg bg-navy-950 px-3 py-1 text-xs font-bold text-white">
                  Step {item.step}
                </span>
                <h3 className="mt-4 text-lg font-bold text-slate-900">{item.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{item.detail}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Why CareerConnect AI */}
      <section id="why-us" className="py-20 bg-navy-950 text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-blue-400">
                Why CareerConnect AI
              </p>
              <h2 className="mt-2 text-3xl font-extrabold">
                Honest Guidance Over Black-Box Hype
              </h2>
              <p className="mt-4 text-slate-300 leading-relaxed">
                Most portals hide rejection gaps or invent inflated scores. CareerConnect AI treats candidates like engineers—showing exact requirement comparisons, clear disclaimers, and editable resume improvements you approve yourself.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {[
                'Supports 14+ academic branches (CSE, AIML, ECE, Mechanical, BCA/MCA & more)',
                'Distinguishes general employer recommendations from verified live vacancies',
                'Never fabricates candidate experience or live job listings',
                'Full user ownership: private resumes, explicit AI consent & manual apply links',
              ].map((point) => (
                <div
                  key={point}
                  className="rounded-xl border border-slate-800 bg-navy-900 p-4 text-sm text-slate-200 flex items-start gap-2.5"
                >
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-blue-400 mt-0.5" />
                  <span>{point}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-500">
          <div className="flex items-center gap-2 font-semibold text-slate-800">
            <Compass className="h-4 w-4 text-blue-600" />
            CareerConnect AI — Find Your Career. Match Your Skills. Build Your Future.
          </div>
          <div className="flex items-center gap-6">
            <Link to="/explore-jobs" className="hover:text-slate-900">Explore Jobs</Link>
            <Link to="/login" className="hover:text-slate-900">Sign In</Link>
            <Link to="/register" className="hover:text-slate-900">Create Account</Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
