import React, { useEffect, useRef, useState } from 'react'
import { AlertTriangle, Maximize2, ShieldAlert, LogOut } from 'lucide-react'
import { api } from '../api'

export async function requestExamFullscreen() {
  try {
    if (!document.fullscreenElement && document.documentElement.requestFullscreen) {
      await document.documentElement.requestFullscreen()
    }
  } catch {
    // Browser may block fullscreen if not triggered directly by a user gesture
  }
}

export async function exitExamFullscreen() {
  try {
    if (document.fullscreenElement && document.exitFullscreen) {
      await document.exitFullscreen()
    }
  } catch {
    // Ignore
  }
}

export default function ExamMonitor({ attempt, onAttemptUpdated }) {
  const [warningModal, setWarningModal] = useState(null)
  const [isFullscreen, setIsFullscreen] = useState(Boolean(document.fullscreenElement))
  const lastViolationTsRef = useRef(0)
  const intentionalExitRef = useRef(false)

  const stage = attempt?.current_stage
  const isMonitored =
    attempt &&
    attempt.status === 'IN_PROGRESS' &&
    ['APTITUDE', 'CODING', 'HR'].includes(stage)

  useEffect(() => {
    if (!isMonitored) return

    const triggerViolation = async (violationType, details) => {
      const now = Date.now()
      // Debounce simultaneous blur + visibilitychange + fullscreenchange events within 1.2s
      if (now - lastViolationTsRef.current < 1200) return
      lastViolationTsRef.current = now

      try {
        const updated = await api.logViolation(attempt.id, violationType, stage, details)
        onAttemptUpdated(updated)
        if (updated.status !== 'TERMINATED') {
          setWarningModal({
            type: violationType,
            details,
            count: updated.violation_count,
          })
        } else {
          setWarningModal(null)
        }
      } catch {
        // Ignore transient network errors
      }
    }

    const onVisibilityChange = () => {
      if (document.visibilityState !== 'visible') {
        triggerViolation('VISIBILITY_HIDDEN', 'Tab switched or browser minimized during active exam.')
      }
    }

    const onWindowBlur = () => {
      triggerViolation('WINDOW_BLUR', 'Browser window lost focus during active exam.')
    }

    const onFullscreenChange = () => {
      const active = Boolean(document.fullscreenElement)
      setIsFullscreen(active)
      if (!active && !intentionalExitRef.current) {
        triggerViolation('FULLSCREEN_EXIT', 'Exited fullscreen mode during monitored round.')
      }
    }

    const onPageHide = () => {
      if (intentionalExitRef.current) return
      const payload = JSON.stringify({
        reason: 'Candidate closed the browser tab/window or navigated away during an active exam.',
      })
      if (navigator.sendBeacon) {
        const blob = new Blob([payload], { type: 'application/json' })
        navigator.sendBeacon(`/api/attempts/${attempt.id}/terminate`, blob)
      }
    }

    const onBeforeUnload = (e) => {
      if (intentionalExitRef.current) return
      e.preventDefault()
      e.returnValue = ''
    }

    document.addEventListener('visibilitychange', onVisibilityChange)
    window.addEventListener('blur', onWindowBlur)
    document.addEventListener('fullscreenchange', onFullscreenChange)
    window.addEventListener('pagehide', onPageHide)
    window.addEventListener('beforeunload', onBeforeUnload)

    return () => {
      document.removeEventListener('visibilitychange', onVisibilityChange)
      window.removeEventListener('blur', onWindowBlur)
      document.removeEventListener('fullscreenchange', onFullscreenChange)
      window.removeEventListener('pagehide', onPageHide)
      window.removeEventListener('beforeunload', onBeforeUnload)
    }
  }, [isMonitored, attempt?.id, stage, onAttemptUpdated])

  if (!isMonitored) return null

  const handleExplicitExit = async () => {
    intentionalExitRef.current = true
    await exitExamFullscreen()
    try {
      const updated = await api.terminateAttempt(
        attempt.id,
        `Candidate clicked Exit Exam during ${stage} round.`
      )
      onAttemptUpdated(updated)
    } finally {
      intentionalExitRef.current = false
    }
  }

  return (
    <>
      <div className="bg-navy-900 text-white rounded-xl px-4 py-3 mb-5 flex flex-wrap items-center justify-between gap-3 border border-navy-700 shadow-sm">
        <div className="flex items-center gap-2.5 text-sm">
          <ShieldAlert className="w-5 h-5 text-amber-300 shrink-0" />
          <div>
            <span className="font-semibold">Exam Proctoring Active:</span>{' '}
            <span className="text-blue-100">
              Fullscreen, tab-switch, and window visibility monitoring enabled. Violations:{' '}
              <strong className="text-white">{attempt.violation_count} / 3</strong>
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {!isFullscreen && (
            <button
              type="button"
              onClick={requestExamFullscreen}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-blue-600 hover:bg-blue-500 text-white"
            >
              <Maximize2 className="w-3.5 h-3.5" />
              Enter Fullscreen
            </button>
          )}
          <button
            type="button"
            onClick={handleExplicitExit}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-red-600 hover:bg-red-500 text-white"
          >
            <LogOut className="w-3.5 h-3.5" />
            Exit Exam
          </button>
        </div>
      </div>

      {warningModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/70 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 border border-red-200 shadow-xl">
            <div className="flex items-center gap-3 text-red-700 mb-3">
              <AlertTriangle className="w-6 h-6 shrink-0" />
              <h3 className="text-lg font-bold">Exam Monitoring Warning ({warningModal.count}/3)</h3>
            </div>
            <p className="text-sm text-slate-700 mb-2">{warningModal.details}</p>
            <p className="text-xs text-slate-500 mb-5">
              Recorded event: <code className="bg-slate-100 px-1.5 py-0.5 rounded">{warningModal.type}</code>.
              Reaching 3 violations or closing the exam window will mark this attempt as <strong>TERMINATED</strong>, requiring admin authorization to resume.
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={async () => {
                  await requestExamFullscreen()
                  setWarningModal(null)
                }}
                className="px-4 py-2 rounded-lg text-sm font-semibold bg-navy-900 hover:bg-navy-700 text-white"
              >
                Re-enter Fullscreen &amp; Continue
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
