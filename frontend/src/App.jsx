import React, { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './api'
import Navbar from './components/Navbar'
import ProgressTracker from './components/ProgressTracker'
import ExamMonitor, { exitExamFullscreen } from './components/ExamMonitor'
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
  const [terminationSeconds, setTerminationSeconds] = useState(10)
  const terminationStartedAtRef = useRef(null)
  const terminationTimeoutRef = useRef(null)
  const terminationIntervalRef = useRef(null)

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
    if (terminationTimeoutRef.current) clearTimeout(terminationTimeoutRef.current)
    if (terminationIntervalRef.current) clearInterval(terminationIntervalRef.current)
    terminationTimeoutRef.current = null
    terminationIntervalRef.current = null
    terminationStartedAtRef.current = null
    localStorage.removeItem(STORAGE_KEY)
    setAttempt(null)
    setView('candidate')
    setTerminationSeconds(10)
  }, [])

  useEffect(() => {
    if (attempt?.status !== 'TERMINATED') {
      terminationStartedAtRef.current = null
      return
    }

    setView('candidate')
    exitExamFullscreen()
    const startedAt =
      terminationStartedAtRef.current?.attemptId === attempt.id
        ? terminationStartedAtRef.current.startedAt
        : Date.now()
    terminationStartedAtRef.current = { attemptId: attempt.id, startedAt }
    const updateCountdown = () => {
      setTerminationSeconds(Math.max(0, Math.ceil((startedAt + 10000 - Date.now()) / 1000)))
    }
    updateCountdown()

    const timeout = setTimeout(handleStartFresh, Math.max(0, startedAt + 10000 - Date.now()))
    const interval = setInterval(updateCountdown, 250)
    terminationTimeoutRef.current = timeout
    terminationIntervalRef.current = interval

    return () => {
      clearTimeout(timeout)
      clearInterval(interval)
      if (terminationTimeoutRef.current === timeout) terminationTimeoutRef.current = null
      if (terminationIntervalRef.current === interval) terminationIntervalRef.current = null
    }
  }, [attempt?.id, attempt?.status, handleStartFresh])

  const isTerminated = attempt?.status === 'TERMINATED'
  const isExamLocked = Boolean(
    isTerminated ||
      (attempt &&
        attempt.status === 'IN_PROGRESS' &&
        ['APTITUDE', 'CODING', 'HR'].includes(attempt.current_stage))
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

    if (attempt.status === 'TERMINATED') {
      return (
        <div className="bg-white border border-red-200 rounded-xl p-8 sm:p-10 text-center shadow-sm">
          <h2 className="text-2xl font-bold text-red-800">Your Interview Has Been Terminated</h2>
          {attempt.termination_reason && (
            <p className="mt-3 text-sm text-slate-600">{attempt.termination_reason}</p>
          )}
          <p className="mt-5 text-sm font-medium text-slate-700">
            Redirecting to Domain Selection in 10 seconds...
          </p>
          <div
            className="mx-auto mt-3 flex h-14 w-14 items-center justify-center rounded-full bg-red-50 text-2xl font-bold text-red-800"
            role="timer"
            aria-live="polite"
          >
            {terminationSeconds}
          </div>
        </div>
      )
    }

    if (attempt.current_stage === 'FINAL_RESULT') {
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
        {view === 'admin' && !isTerminated ? (
          <AdminDashboard
            onAttemptAuthorized={(updated) => {
              if (attempt?.id === updated.id) setAttempt(updated)
            }}
          />
        ) : (
          <>
            {!isTerminated && (
              <>
                <ProgressTracker attempt={attempt} />
                <ExamMonitor attempt={attempt} onAttemptUpdated={handleAttemptUpdated} />
              </>
            )}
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
