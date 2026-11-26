import React, { useEffect, useState } from 'react'
import {
  Award,
  CheckCircle2,
  XCircle,
  ShieldAlert,
  RefreshCw,
  RotateCcw,
} from 'lucide-react'
import { api } from '../api'
import { exitExamFullscreen } from './ExamMonitor'

export default function FinalResultStage({ attempt, onAttemptUpdated, onStartFresh }) {
  const [checking, setChecking] = useState(false)

  useEffect(() => {
    exitExamFullscreen()
  }, [])

  const isTerminated = attempt.status === 'TERMINATED'
  const isPass = attempt.final_result === 'PASS'

  const handleRefreshStatus = async () => {
    setChecking(true)
    try {
      const updated = await api.getAttempt(attempt.id)
      onAttemptUpdated(updated)
    } finally {
      setChecking(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-5">
          <div>
            <span className="inline-block text-xs font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-2">
              Placement Interview Summary • {attempt.id}
            </span>
            <h2 className="text-2xl font-bold text-navy-900">{attempt.domain}</h2>
            <p className="text-sm text-slate-600 mt-1">
              {isTerminated
                ? attempt.termination_reason || 'Attempt was terminated due to exam monitoring rules.'
                : isPass
                ? 'Congratulations! You have successfully cleared all placement interview rounds.'
                : 'Interview process concluded. Review your round-by-round scores and feedback below.'}
            </p>
          </div>

          <div
            className={`px-5 py-3 rounded-xl border text-center min-w-[170px] ${
              isTerminated
                ? 'bg-amber-50 border-amber-300 text-amber-900'
                : isPass
                ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
                : 'bg-red-50 border-red-200 text-red-800'
            }`}
          >
            <div className="flex items-center justify-center gap-2 font-bold text-xl">
              {isTerminated ? (
                <ShieldAlert className="w-6 h-6" />
              ) : isPass ? (
                <Award className="w-6 h-6" />
              ) : (
                <XCircle className="w-6 h-6" />
              )}
              <span>{attempt.final_result || attempt.status}</span>
            </div>
            {attempt.overall_score !== null && attempt.overall_score !== undefined && (
              <p className="text-xs font-semibold mt-1">Overall Score: {attempt.overall_score}%</p>
            )}
          </div>
        </div>

        {isTerminated && (
          <div className="mt-5 p-4 rounded-xl bg-amber-50 border border-amber-200 text-sm text-amber-900 flex flex-wrap items-center justify-between gap-3">
            <div>
              <strong>Attempt Locked:</strong> This attempt cannot be restarted without Admin authorization. Ask your placement coordinator to click <em>Authorize Resume</em> in the Admin Dashboard.
            </div>
            <button
              type="button"
              disabled={checking}
              onClick={handleRefreshStatus}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-navy-900 hover:bg-navy-700 text-white text-xs font-semibold"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${checking ? 'animate-spin' : ''}`} />
              <span>{checking ? 'Checking...' : 'Check Admin Authorization'}</span>
            </button>
          </div>
        )}

        {/* Score Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 my-6">
          {[
            {
              title: 'Resume Screening',
              score: attempt.resume_score,
              passed: attempt.resume_eligible,
              cutoff: '80% cutoff',
            },
            {
              title: 'Round 1: Aptitude',
              score: attempt.aptitude_score,
              passed: attempt.aptitude_passed,
              cutoff: '60% cutoff',
            },
            {
              title: 'Round 2: Coding',
              score: attempt.coding_score,
              passed: attempt.coding_passed,
              cutoff: '60% cutoff',
            },
            {
              title: 'Round 3: AI HR',
              score: attempt.hr_score,
              passed: attempt.hr_passed,
              cutoff: '60% cutoff',
            },
          ].map((card) => (
            <div key={card.title} className="bg-slate-50 border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-slate-600">{card.title}</span>
                {card.passed === true && <CheckCircle2 className="w-4 h-4 text-emerald-600" />}
                {card.passed === false && <XCircle className="w-4 h-4 text-red-600" />}
              </div>
              <div className="text-2xl font-bold text-navy-900">
                {card.score !== null && card.score !== undefined ? `${card.score}%` : 'Not Attempted'}
              </div>
              <p className="text-xs text-slate-500 mt-1">{card.cutoff}</p>
            </div>
          ))}
        </div>

        {/* Individual Round Feedback */}
        <div className="space-y-4">
          <h3 className="text-base font-bold text-navy-900">Individual Round Feedback</h3>

          {attempt.resume_feedback && (
            <div className="border border-slate-200 rounded-xl p-4">
              <h4 className="text-sm font-semibold text-navy-900 mb-1">Resume Screening Feedback</h4>
              <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                {attempt.resume_feedback.improvement_suggestions?.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </div>
          )}

          {attempt.aptitude_feedback && (
            <div className="border border-slate-200 rounded-xl p-4">
              <h4 className="text-sm font-semibold text-navy-900 mb-1">Round 1: Aptitude Feedback</h4>
              <p className="text-sm text-slate-700">{attempt.aptitude_feedback.summary}</p>
            </div>
          )}

          {attempt.coding_feedback && (
            <div className="border border-slate-200 rounded-xl p-4">
              <h4 className="text-sm font-semibold text-navy-900 mb-1">Round 2: Coding Feedback</h4>
              <p className="text-sm text-slate-700 mb-2">{attempt.coding_feedback.summary}</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {attempt.coding_feedback.question_results?.map((qr) => (
                  <div key={qr.question_id} className="text-xs bg-slate-50 border border-slate-200 rounded-lg p-2.5">
                    <strong>{qr.title}</strong> ({qr.difficulty}, {qr.language.toUpperCase()}): {qr.passed_count}/{qr.total_count} test cases passed ({qr.score}%)
                  </div>
                ))}
              </div>
            </div>
          )}

          {attempt.hr_feedback && (
            <div className="border border-slate-200 rounded-xl p-4 space-y-2">
              <h4 className="text-sm font-semibold text-navy-900">Round 3: AI HR Interview Feedback</h4>
              <p className="text-sm text-slate-700">{attempt.hr_feedback.feedback}</p>
              {attempt.hr_feedback.dimensions && (
                <div className="flex flex-wrap gap-3 text-xs font-medium text-navy-900 pt-1">
                  <span className="bg-blue-50 border border-blue-200 px-2.5 py-1 rounded">
                    Relevance: {attempt.hr_feedback.dimensions.relevance}%
                  </span>
                  <span className="bg-blue-50 border border-blue-200 px-2.5 py-1 rounded">
                    Communication: {attempt.hr_feedback.dimensions.communication}%
                  </span>
                  <span className="bg-blue-50 border border-blue-200 px-2.5 py-1 rounded">
                    Clarity: {attempt.hr_feedback.dimensions.clarity}%
                  </span>
                </div>
              )}
            </div>
          )}
        </div>

        {!isTerminated && (
          <div className="mt-6 pt-5 border-t border-slate-100 flex justify-end">
            <button
              type="button"
              onClick={onStartFresh}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white text-sm font-semibold"
            >
              <RotateCcw className="w-4 h-4" />
              <span>Start New Placement Attempt</span>
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
