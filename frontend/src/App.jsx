import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import ProtectedRoute from './components/common/ProtectedRoute'
import AppLayout from './layouts/AppLayout'
import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import FindJobsPage from './pages/FindJobsPage'
import RecommendedJobsPage from './pages/RecommendedJobsPage'
import CompaniesPage from './pages/CompaniesPage'
import ResumeAnalyzerPage from './pages/ResumeAnalyzerPage'
import SkillGapPage from './pages/SkillGapPage'
import CareerAdvisorPage from './pages/CareerAdvisorPage'
import ApplicationTrackerPage from './pages/ApplicationTrackerPage'
import ProfilePage from './pages/ProfilePage'
import SettingsPage from './pages/SettingsPage'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/explore-jobs" element={<FindJobsPage publicMode />} />

          <Route
            element={
              <ProtectedRoute>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/jobs" element={<FindJobsPage />} />
            <Route path="/recommended-jobs" element={<RecommendedJobsPage />} />
            <Route path="/companies" element={<CompaniesPage />} />
            <Route
              path="/resume-analyzer"
              element={<ResumeAnalyzerPage initialTab="audit" />}
            />
            <Route
              path="/shortlist-analyzer"
              element={<ResumeAnalyzerPage initialTab="shortlist" />}
            />
            <Route path="/skill-gap" element={<SkillGapPage />} />
            <Route path="/career-advisor" element={<CareerAdvisorPage />} />
            <Route path="/applications" element={<ApplicationTrackerPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
