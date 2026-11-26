import React, { useEffect, useRef, useState } from 'react'
import { Clock, CheckCircle2, ArrowRight, AlertCircle } from 'lucide-react'
import { api } from '../api'
import { requestExamFullscreen } from './ExamMonitor'

function formatTimer(seconds) {
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

export default function AptitudeStage({ attempt, onAttemptUpdated }) {
  const questions = attempt.aptitude_questions || []
  const [answers, setAnswers] = useState({})
  const [currentIdx, setCurrentIdx] = useState(0)
  const [secondsLeft, setSecondsLeft] = useState(attempt.aptitude_remaining_seconds ?? 900)
  const [submitting, setSubmitting] = useState(false)
  const [startingCoding, setStartingCoding] = useState(false)
  const [error, setError] = useState('')
  const autoSubmittedRef = useRef(false)

  useEffect(() => {
    setSecondsLeft(attempt.aptitude_remaining_seconds ?? 900)
  }, [attempt.id, attempt.aptitude_remaining_seconds])

  const handleSubmit = async () => {
    if (submitting) return
    setSubmitting(true)
    setError('')
    try {
      const updated = await api.submitAptitude(attempt.id, answers)
      onAttemptUpdated(updated)
    } catch (err) {
      setError(err.message || 'Failed to submit Aptitude Test.')
    } finally {
      setSubmitting(false)
    }
  }

  useEffect(() => {
    if (attempt.current_stage !== 'APTITUDE' || attempt.status !== 'IN_PROGRESS') return
    const interval = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(interval)
          if (!autoSubmittedRef.current) {
            autoSubmittedRef.current = true
            handleSubmit()
          }
          return 0
        }
        return prev - 1
      })
    }, 1000)
    return () => clearInterval(interval)
  }, [attempt.current_stage, attempt.status])

  // Passed Aptitude -> Ready to unlock Coding Round
  if (attempt.current_stage === 'CODING_READY' && attempt.aptitude_feedback) {
    const fb = attempt.aptitude_feedback
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <span className="inline-block text-xs font-semibold uppercase text-emerald-800 bg-emerald-50 px-2.5 py-1 rounded-md mb-2">
              Round 1 Passed
            </span>
            <h2 className="text-xl font-bold text-navy-900">Aptitude Test Completed</h2>
            <p className="text-sm text-slate-600 mt-1">{fb.summary}</p>
          </div>
          <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl px-4 py-2 text-2xl font-bold flex items-center gap-2">
            <CheckCircle2 className="w-6 h-6" />
            <span>{attempt.aptitude_score}%</span>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {Object.entries(fb.category_breakdown || {}).map(([cat, stat]) => (
            <div key={cat} className="bg-slate-50 border border-slate-200 rounded-lg p-4">
              <p className="text-xs font-medium text-slate-500">{cat}</p>
              <p className="text-lg font-bold text-navy-900 mt-1">
                {stat.correct} / {stat.total} correct
              </p>
            </div>
          ))}
        </div>

        <div className="flex justify-end pt-2">
          <button
            type="button"
            disabled={startingCoding}
            onClick={async () => {
              setStartingCoding(true)
              try {
                await requestExamFullscreen()
                const updated = await api.startCoding(attempt.id)
                onAttemptUpdated(updated)
              } catch (err) {
                setError(err.message || 'Could not start Coding Round.')
              } finally {
                setStartingCoding(false)
              }
            }}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm"
          >
            <span>{startingCoding ? 'Loading Coding Environment...' : 'Start Round 2: Coding Test'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    )
  }

  const currentQ = questions[currentIdx]
  if (!currentQ) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-6 text-sm text-slate-600">
        Loading aptitude questions...
      </div>
    )
  }

  const answeredCount = Object.values(answers).filter((v) => v !== undefined && v !== null).length

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div>
          <span className="inline-block text-xs font-semibold uppercase text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-1">
            Round 1 • Quantitative, Logical &amp; Verbal
          </span>
          <h2 className="text-xl font-bold text-navy-900">
            Aptitude Assessment ({answeredCount}/{questions.length} Answered)
          </h2>
        </div>

        <div
          className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg font-mono text-base font-bold border ${
            secondsLeft <= 120
              ? 'bg-red-50 border-red-200 text-red-700'
              : 'bg-navy-900 border-navy-900 text-white'
          }`}
        >
          <Clock className="w-4 h-4" />
          <span>{formatTimer(secondsLeft)}</span>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {questions.map((q, idx) => {
          const isAnswered = answers[q.id] !== undefined && answers[q.id] !== null
          const isActive = idx === currentIdx
          return (
            <button
              key={q.id}
              type="button"
              onClick={() => setCurrentIdx(idx)}
              className={`w-9 h-9 rounded-lg text-xs font-bold border transition-colors ${
                isActive
                  ? 'bg-navy-900 text-white border-navy-900'
                  : isAnswered
                  ? 'bg-blue-50 text-navy-900 border-blue-300'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
              }`}
            >
              {idx + 1}
            </button>
          )
        })}
      </div>

      <div className="border border-slate-200 rounded-xl p-5 bg-slate-50/50">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-semibold uppercase tracking-wide text-navy-700">
            Question {currentIdx + 1} of {questions.length} • {currentQ.category}
          </span>
        </div>
        <p className="text-base font-medium text-slate-900 mb-4">{currentQ.question}</p>

        <div className="space-y-2.5">
          {currentQ.options.map((opt, optIdx) => {
            const checked = answers[currentQ.id] === optIdx
            return (
              <label
                key={optIdx}
                className={`flex items-center gap-3 p-3.5 rounded-lg border cursor-pointer transition-colors ${
                  checked
                    ? 'bg-blue-50 border-navy-700 text-navy-900'
                    : 'bg-white border-slate-200 hover:border-slate-300 text-slate-800'
                }`}
              >
                <input
                  type="radio"
                  name={currentQ.id}
                  checked={checked}
                  onChange={() => setAnswers((prev) => ({ ...prev, [currentQ.id]: optIdx }))}
                  className="w-4 h-4 text-navy-900"
                />
                <span className="text-sm">{opt}</span>
              </label>
            )
          })}
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
        <div className="flex gap-2">
          <button
            type="button"
            disabled={currentIdx === 0}
            onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
            className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40"
          >
            Previous
          </button>
          <button
            type="button"
            disabled={currentIdx === questions.length - 1}
            onClick={() => setCurrentIdx((i) => Math.min(questions.length - 1, i + 1))}
            className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-40"
          >
            Next
          </button>
        </div>

        <button
          type="button"
          disabled={submitting}
          onClick={handleSubmit}
          className="px-6 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-60"
        >
          {submitting ? 'Submitting Answers...' : 'Submit Aptitude Test'}
        </button>
      </div>
    </div>
  )
}
