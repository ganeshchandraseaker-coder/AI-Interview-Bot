import React from 'react'
import { GraduationCap, ShieldCheck, LayoutDashboard, RotateCcw } from 'lucide-react'

export default function Navbar({
  view,
  onChangeView,
  attempt,
  isExamLocked,
  onStartFresh,
}) {
  return (
    <header className="bg-navy-900 text-white border-b border-navy-700 shadow-sm sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-navy-700 border border-blue-400/30 flex items-center justify-center">
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-bold tracking-tight leading-tight">
              AI Interview Bot
            </h1>
            <p className="text-xs text-blue-200 hidden sm:block">
              Arts &amp; Science College Placement Portal
            </p>
          </div>
        </div>

        <nav className="flex items-center gap-2 sm:gap-3">
          {attempt && (
            <span className="hidden md:inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-navy-800 border border-blue-400/30 text-blue-100">
              <ShieldCheck className="w-3.5 h-3.5 text-blue-300" />
              Attempt: {attempt.id}
            </span>
          )}

          <button
            type="button"
            onClick={() => onChangeView('candidate')}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              view === 'candidate'
                ? 'bg-white text-navy-900'
                : 'text-blue-100 hover:bg-navy-800'
            }`}
          >
            Candidate Portal
          </button>

          <button
            type="button"
            disabled={isExamLocked}
            onClick={() => onChangeView('admin')}
            title={isExamLocked ? 'Finish or exit current monitored round first' : 'Open Admin Dashboard'}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              view === 'admin'
                ? 'bg-white text-navy-900'
                : 'text-blue-100 hover:bg-navy-800'
            } ${isExamLocked ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            <LayoutDashboard className="w-4 h-4" />
            <span>Admin</span>
          </button>

          {attempt && !isExamLocked && attempt.status !== 'TERMINATED' && (
            <button
              type="button"
              onClick={onStartFresh}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium bg-navy-700 hover:bg-blue-700 text-white border border-blue-400/30"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">New Session</span>
            </button>
          )}
        </nav>
      </div>
    </header>
  )
}
