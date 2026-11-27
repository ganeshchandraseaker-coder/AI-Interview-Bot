import React from 'react'
import { CheckCircle2, Lock, CircleDot } from 'lucide-react'

const STEPS = [
  { key: 'RESUME', label: 'Domain & Resume' },
  { key: 'APTITUDE', label: 'Round 1: Aptitude' },
  { key: 'CODING', label: 'Round 2: Coding' },
  { key: 'HR', label: 'Round 3: AI HR' },
  { key: 'FINAL_RESULT', label: 'Final Result' },
]

function resolveStepIndex(attempt) {
  if (!attempt) return 0
  const stage = attempt.current_stage
  if (stage === 'RESUME_REJECTED' || stage === 'APTITUDE_READY') return 0
  if (stage === 'APTITUDE' || stage === 'CODING_READY') return 1
  if (stage === 'CODING' || stage === 'HR_READY') return 2
  if (stage === 'HR') return 3
  return 4
}

export default function ProgressTracker({ attempt }) {
  const activeIdx = resolveStepIndex(attempt)

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm mb-6">
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
        {STEPS.map((step, idx) => {
          const isCompleted =
            (idx === 0 && Boolean(attempt?.resume_eligible || attempt?.resume_feedback)) ||
            (idx === 1 && attempt?.aptitude_passed === true) ||
            (idx === 2 && attempt?.coding_passed === true) ||
            (idx === 3 && attempt?.hr_score !== null && attempt?.hr_score !== undefined) ||
            (idx === 4 && attempt?.current_stage === 'FINAL_RESULT')

          const isCurrent = idx === activeIdx && !isCompleted

          return (
            <div
              key={step.key}
              className={`flex items-center gap-2.5 p-2.5 rounded-lg border text-sm ${
                isCompleted
                  ? 'bg-blue-50 border-blue-200 text-navy-900'
                  : isCurrent
                  ? 'bg-navy-900 border-navy-900 text-white'
                  : 'bg-slate-50 border-slate-200 text-slate-500'
              }`}
            >
              {isCompleted ? (
                <CheckCircle2 className="w-4 h-4 text-blue-700 shrink-0" />
              ) : isCurrent ? (
                <CircleDot className="w-4 h-4 text-blue-300 shrink-0" />
              ) : (
                <Lock className="w-4 h-4 text-slate-400 shrink-0" />
              )}
              <span className="font-medium truncate">{step.label}</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
