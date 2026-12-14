import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import LandingPage from '../pages/LandingPage'
import LoginPage from '../pages/LoginPage'
import { AuthProvider } from '../context/AuthContext'
import JobCard from '../components/jobs/JobCard'
import StatusBadge from '../components/common/StatusBadge'

describe('CareerConnect AI Frontend Components', () => {
  it('renders LandingPage hero heading, tagline, and primary CTAs', () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>
    )
    expect(
      screen.getByRole('heading', {
        name: /Find Your Career\. Match Your Skills\. Build Your Future\./i,
      })
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Get Started Free/i })).toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: /Explore Jobs/i }).length).toBeGreaterThanOrEqual(1)
  })

  it('renders LoginPage form controls', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LoginPage />
        </MemoryRouter>
      </AuthProvider>
    )
    expect(screen.getByRole('heading', { name: /Welcome back/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Sign In/i })).toBeInTheDocument()
  })

  it('renders JobCard with source attribution and honest unknown salary/deadline labels', () => {
    const sampleJob = {
      id: 1,
      title: 'Machine Learning Intern',
      company_name: 'DeepTech Labs',
      source_name: 'Remotive',
      work_mode: 'Remote',
      employment_type: 'Internship',
      category: 'AI and Machine Learning',
      location_raw: 'Worldwide',
      description_plain: 'Work on Python and PyTorch pipelines.',
      required_skills: ['Python', 'PyTorch'],
      salary_display: null,
      application_deadline: null,
      publication_date: '2026-12-01T10:00:00',
      original_url: 'https://remotive.com/example',
      last_verified_at: '2026-12-12T10:00:00Z',
    }

    render(<JobCard job={sampleJob} />)
    expect(screen.getByText('Machine Learning Intern')).toBeInTheDocument()
    expect(screen.getByText(/Source: Remotive/i)).toBeInTheDocument()
    expect(screen.getByText(/Not disclosed/i)).toBeInTheDocument()
    expect(screen.getByText(/Not specified/i)).toBeInTheDocument()
  })

  it('renders StatusBadge accurately', () => {
    render(<StatusBadge label="Potentially Eligible" variant="amber" />)
    expect(screen.getByText('Potentially Eligible')).toBeInTheDocument()
  })
})
