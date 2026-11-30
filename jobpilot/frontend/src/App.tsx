import { Route, Routes } from 'react-router-dom'
import { AppShell } from './components/layout/AppShell'
import { CustomCursor } from './components/ui/CustomCursor'
import Overview from './pages/Overview'
import MyResume from './pages/MyResume'
import CandidateProfile from './pages/CandidateProfile'
import JobDiscovery from './pages/JobDiscovery'
import AIMatches from './pages/AIMatches'
import SavedJobs from './pages/SavedJobs'
import ApplicationTracker from './pages/ApplicationTracker'
import ResumeBuilder from './pages/ResumeBuilder'
import CoverLetterGenerator from './pages/CoverLetterGenerator'
import AgentControlCenter from './pages/AgentControlCenter'
import AgentActivityLogs from './pages/AgentActivityLogs'
import ApprovalQueue from './pages/ApprovalQueue'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

export default function App() {
  return (
    <>
      <CustomCursor />
      <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<Overview />} />
        <Route path="/resume" element={<MyResume />} />
        <Route path="/profile" element={<CandidateProfile />} />
        <Route path="/jobs" element={<JobDiscovery />} />
        <Route path="/matches" element={<AIMatches />} />
        <Route path="/saved" element={<SavedJobs />} />
        <Route path="/applications" element={<ApplicationTracker />} />
        <Route path="/resume-builder" element={<ResumeBuilder />} />
        <Route path="/cover-letter" element={<CoverLetterGenerator />} />
        <Route path="/agent" element={<AgentControlCenter />} />
        <Route path="/logs" element={<AgentActivityLogs />} />
        <Route path="/approvals" element={<ApprovalQueue />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
    </>
  )
}