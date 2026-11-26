import React, { useState } from 'react'
import {
  Briefcase,
  UploadCloud,
  FileText,
  CheckCircle2,
  XCircle,
  AlertCircle,
  ArrowRight,
  ShieldCheck,
} from 'lucide-react'
import { api } from '../api'
import { requestExamFullscreen } from './ExamMonitor'

export default function DomainResumeStage({
  domains,
  attempt,
  onAttemptCreated,
  onAttemptUpdated,
  onResetToNewUpload,
}) {
  const [selectedDomain, setSelectedDomain] = useState(attempt?.domain || '')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [startingAptitude, setStartingAptitude] = useState(false)
  const [error, setError] = useState('')

  const handleUploadAndScreen = async (e) => {
    e.preventDefault()
    if (!selectedDomain) {
      setError('Please select your target placement domain first.')
      return
    }
    if (!file) {
      setError('Please select a PDF resume file to upload.')
      return
    }
    setError('')
    setLoading(true)
    try {
      const data = await api.screenResume(selectedDomain, file)
      onAttemptCreated(data)
    } catch (err) {
      setError(err.message || 'Failed to screen resume.')
    } finally {
      setLoading(false)
    }
  }

  const handleStartAptitude = async () => {
    if (!attempt) return
    setError('')
    setStartingAptitude(true)
    try {
      await requestExamFullscreen()
      const updated = await api.startAptitude(attempt.id)
      onAttemptUpdated(updated)
    } catch (err) {
      setError(err.message || 'Could not start Aptitude Round.')
    } finally {
      setStartingAptitude(false)
    }
  }

  // Show screening result view if attempt already exists in RESUME_REJECTED or APTITUDE_READY
  if (attempt && attempt.resume_feedback) {
    const rf = attempt.resume_feedback
    const eligible = attempt.resume_eligible

    return (
      <div className="space-y-6">
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-5">
            <div>
              <span className="inline-block text-xs font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-2">
                AI Resume Screening Result
              </span>
              <h2 className="text-xl font-bold text-navy-900">{attempt.domain}</h2>
              <p className="text-sm text-slate-600 mt-1">
                File: <span className="font-medium text-slate-800">{attempt.resume_filename}</span> •{' '}
                {rf.page_count} page(s) • {rf.word_count} words extracted
              </p>
            </div>

            <div className="text-right">
              <div
                className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl border font-bold text-2xl ${
                  eligible
                    ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
                    : 'bg-red-50 border-red-200 text-red-800'
                }`}
              >
                {eligible ? <CheckCircle2 className="w-6 h-6" /> : <XCircle className="w-6 h-6" />}
                <span>{attempt.resume_score} / 100</span>
              </div>
              <p className="text-xs text-slate-500 mt-1">Minimum Eligibility: 80%</p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 my-5">
            {[
              { label: 'Domain Skills', val: rf.breakdown.skills_relevance },
              { label: 'Projects & Impact', val: rf.breakdown.projects_experience },
              { label: 'Education', val: rf.breakdown.education },
              { label: 'Structure & Clarity', val: rf.breakdown.structure_clarity },
            ].map((item) => (
              <div key={item.label} className="bg-slate-50 border border-slate-200 rounded-lg p-3.5">
                <p className="text-xs font-medium text-slate-500">{item.label}</p>
                <p className="text-lg font-bold text-navy-900 mt-1">
                  {item.val.score} <span className="text-xs font-normal text-slate-500">/ {item.val.max}</span>
                </p>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-5">
            <div className="border border-slate-200 rounded-lg p-4">
              <h3 className="text-sm font-semibold text-navy-900 mb-2">Matched Domain Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {rf.skills_found?.length ? (
                  rf.skills_found.map((skill) => (
                    <span
                      key={skill}
                      className="px-2.5 py-1 rounded-md text-xs font-medium bg-blue-50 text-navy-900 border border-blue-200"
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">No domain keywords matched.</p>
                )}
              </div>

              {rf.missing_recommended_skills?.length > 0 && (
                <>
                  <h4 className="text-xs font-semibold text-slate-600 mt-4 mb-1.5">
                    Recommended Skills to Highlight
                  </h4>
                  <div className="flex flex-wrap gap-1.5">
                    {rf.missing_recommended_skills.map((skill) => (
                      <span
                        key={skill}
                        className="px-2 py-0.5 rounded text-xs bg-slate-100 text-slate-600 border border-slate-200"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </>
              )}
            </div>

            <div className="border border-slate-200 rounded-lg p-4">
              <h3 className="text-sm font-semibold text-navy-900 mb-2">
                {eligible ? 'Screening Feedback' : 'Improvement Suggestions'}
              </h3>
              <ul className="space-y-2 text-sm text-slate-700 list-disc pl-4">
                {rf.improvement_suggestions?.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
            </div>
          </div>

          {error && (
            <div className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="mt-6 pt-5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-4">
            {eligible ? (
              <>
                <div className="flex items-start gap-2.5 text-xs text-slate-600 max-w-xl">
                  <ShieldCheck className="w-5 h-5 text-navy-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>Exam Proctoring Notice:</strong> Starting Round 1 enables fullscreen mode, tab-switch, and window visibility monitoring. Exiting the exam or closing the browser marks the attempt as <strong>TERMINATED</strong>.
                  </span>
                </div>
                <button
                  type="button"
                  disabled={startingAptitude}
                  onClick={handleStartAptitude}
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-60"
                >
                  <span>{startingAptitude ? 'Starting Round 1...' : 'Start Round 1: Aptitude Test'}</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </>
            ) : (
              <>
                <p className="text-sm text-red-700 font-medium">
                  Score below 80%. Aptitude Round remains locked. Update your resume using the suggestions above and try again.
                </p>
                <button
                  type="button"
                  onClick={onResetToNewUpload}
                  className="px-4 py-2 rounded-lg bg-navy-900 hover:bg-navy-700 text-white text-sm font-semibold"
                >
                  Upload Improved Resume
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
        <div className="mb-5">
          <span className="inline-block text-xs font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-2">
            Step 1 of 4
          </span>
          <h2 className="text-2xl font-bold text-navy-900">Select Placement Domain</h2>
          <p className="text-sm text-slate-600 mt-1">
            No registration required. Choose your target role below and upload your PDF resume for instant AI screening.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {domains.map((domain) => {
            const active = selectedDomain === domain.id
            return (
              <button
                key={domain.id}
                type="button"
                onClick={() => {
                  setSelectedDomain(domain.id)
                  setError('')
                }}
                className={`text-left p-4 rounded-xl border transition-colors ${
                  active
                    ? 'bg-navy-900 text-white border-navy-900 shadow-sm'
                    : 'bg-white text-slate-900 border-slate-200 hover:border-blue-400 hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span className="font-semibold text-sm">{domain.name}</span>
                  <Briefcase className={`w-4 h-4 shrink-0 ${active ? 'text-blue-300' : 'text-navy-700'}`} />
                </div>
                <p className={`text-xs leading-relaxed ${active ? 'text-blue-100' : 'text-slate-600'}`}>
                  {domain.tagline}
                </p>
              </button>
            )
          })}
        </div>
      </div>

      <form onSubmit={handleUploadAndScreen} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
        <div className="mb-4">
          <span className="inline-block text-xs font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-2">
            Step 2 of 4
          </span>
          <h3 className="text-lg font-bold text-navy-900">Upload Resume (PDF Only)</h3>
          <p className="text-sm text-slate-600">
            Selected Domain:{' '}
            <strong className="text-navy-900">{selectedDomain || 'None selected yet'}</strong>
          </p>
        </div>

        <label className="flex flex-col items-center justify-center border-2 border-dashed border-slate-300 hover:border-navy-700 rounded-xl p-8 cursor-pointer bg-slate-50 transition-colors">
          <UploadCloud className="w-10 h-10 text-navy-700 mb-2" />
          <span className="text-sm font-semibold text-navy-900">
            {file ? file.name : 'Click to choose your PDF resume'}
          </span>
          <span className="text-xs text-slate-500 mt-1">
            Text-based PDF up to 8 MB • Analyzed locally using PyMuPDF
          </span>
          <input
            type="file"
            accept=".pdf,application/pdf"
            className="hidden"
            onChange={(e) => {
              setFile(e.target.files?.[0] || null)
              setError('')
            }}
          />
        </label>

        {file && (
          <div className="mt-3 flex items-center gap-2 text-xs text-slate-700 bg-blue-50 border border-blue-200 rounded-lg px-3 py-2">
            <FileText className="w-4 h-4 text-navy-700" />
            <span>Ready to screen: <strong>{file.name}</strong> ({(file.size / 1024).toFixed(1)} KB)</span>
          </div>
        )}

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="mt-5 flex justify-end">
          <button
            type="submit"
            disabled={loading || !selectedDomain || !file}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-50"
          >
            <span>{loading ? 'Analyzing Resume...' : 'Analyze Resume & Check Eligibility'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>
  )
}
