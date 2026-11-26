import React, { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import Navbar from './components/Navbar'
import ProgressTracker from './components/ProgressTracker'
import ExamMonitor from './components/ExamMonitor'
import DomainResumeStage from './components/DomainResumeStage'
import AptitudeStage from './components/AptitudeStage'
import CodingStage from './components/CodingStage'
import HrInterviewStage from './components/HrInterviewStage'
import FinalResultStage from './components/FinalResultStage'
import AdminDashboard from './components/AdminDashboard'

const STORAGE_KEY = 'ai_interview_bot_attempt_id'

export default function App() {
  const [view, setView] = useState('candidate')
  const [domains, setDomains] = useState([])
  const [attempt, setAttempt] = useState(null)
  const [bootLoading, setBootLoading] = useState(true)
  const [bootError, setBootError] = useState('')

  useEffect(() => {
    let active = true
    async function bootstrap() {
      try {
        const domainRes = await api.getDomains()
        if (active) setDomains(domainRes.domains || [])

        const savedId = localStorage.getItem(STORAGE_KEY)
        if (savedId) {
          try {
            const existing = await api.getAttempt(savedId)
            // If coding stage is active, fetch capabilities too
            if (existing.current_stage === 'CODING' && existing.status === 'IN_PROGRESS') {
              const withCaps = await api.startCoding(existing.id)
              if (active) setAttempt(withCaps)
            } else if (active) {
              setAttempt(existing)
            }
          } catch {
            localStorage.removeItem(STORAGE_KEY)
          }
        }
      } catch (err) {
        if (active) setBootError(err.message || 'Could not connect to backend API.')
      } finally {
        if (active) setBootLoading(false)
      }
    }
    bootstrap()
    return () => {
      active = false
    }
  }, [])

  const handleAttemptCreated = useCallback((newAttempt) => {
    localStorage.setItem(STORAGE_KEY, newAttempt.id)
    setAttempt(newAttempt)
  }, [])

  const handleAttemptUpdated = useCallback((updatedAttempt) => {
    setAttempt(updatedAttempt)
  }, [])

  const handleStartFresh = useCallback(() => {
    if (attempt?.status === 'TERMINATED') return
    localStorage.removeItem(STORAGE_KEY)
    setAttempt(null)
    setView('candidate')
  }, [attempt?.status])

  const isExamLocked = Boolean(
    attempt &&
      attempt.status === 'IN_PROGRESS' &&
      ['APTITUDE', 'CODING', 'HR'].includes(attempt.current_stage)
  )

  const renderCandidateStage = () => {
    if (bootLoading) {
      return (
        <div className="bg-white border border-slate-200 rounded-xl p-10 text-center text-sm text-slate-600">
          Loading AI Interview Bot Placement Portal...
        </div>
      )
    }
    if (bootError) {
      return (
        <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-sm text-red-800">
          <strong>Backend Connection Error:</strong> {bootError}. Ensure FastAPI is running on port 8000.
        </div>
      )
    }

    if (!attempt) {
      return (
        <DomainResumeStage
          domains={domains}
          attempt={null}
          onAttemptCreated={handleAttemptCreated}
          onAttemptUpdated={handleAttemptUpdated}
          onResetToNewUpload={handleStartFresh}
        />
      )
    }

    if (attempt.status === 'TERMINATED' || attempt.current_stage === 'FINAL_RESULT') {
      return (
        <FinalResultStage
          attempt={attempt}
          onAttemptUpdated={handleAttemptUpdated}
          onStartFresh={handleStartFresh}
        />
      )
    }

    if (attempt.current_stage === 'RESUME_REJECTED' || attempt.current_stage === 'APTITUDE_READY') {
      return (
        <DomainResumeStage
          domains={domains}
          attempt={attempt}
          onAttemptCreated={handleAttemptCreated}
          onAttemptUpdated={handleAttemptUpdated}
          onResetToNewUpload={handleStartFresh}
        />
      )
    }

    if (attempt.current_stage === 'APTITUDE' || attempt.current_stage === 'CODING_READY') {
      return <AptitudeStage attempt={attempt} onAttemptUpdated={handleAttemptUpdated} />
    }

    if (attempt.current_stage === 'CODING' || attempt.current_stage === 'HR_READY') {
      return <CodingStage attempt={attempt} onAttemptUpdated={handleAttemptUpdated} />
    }

    if (attempt.current_stage === 'HR') {
      return <HrInterviewStage attempt={attempt} onAttemptUpdated={handleAttemptUpdated} />
    }

    return (
      <FinalResultStage
        attempt={attempt}
        onAttemptUpdated={handleAttemptUpdated}
        onStartFresh={handleStartFresh}
      />
    )
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar
        view={view}
        onChangeView={setView}
        attempt={attempt}
        isExamLocked={isExamLocked}
        onStartFresh={handleStartFresh}
      />

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {view === 'admin' ? (
          <AdminDashboard
            onAttemptAuthorized={(updated) => {
              if (attempt?.id === updated.id) setAttempt(updated)
            }}
          />
        ) : (
          <>
            <ProgressTracker attempt={attempt} />
            <ExamMonitor attempt={attempt} onAttemptUpdated={handleAttemptUpdated} />
            {renderCandidateStage()}
          </>
        )}
      </main>

      <footer className="bg-white border-t border-slate-200 py-4 text-center text-xs text-slate-500">
        AI Interview Bot • Arts &amp; Science College Placement Interview System
      </footer>
    </div>
  )
}
