import React, { useState } from 'react'
import {
  Briefcase,
  UploadCloud,
  FileText,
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
      setError(err.message || 'Could not start Aptitude Test.')
    } finally {
      setStartingAptitude(false)
    }
  }

  if (attempt && attempt.resume_feedback) {
    const feedback = attempt.resume_feedback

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
                {feedback.page_count} page(s) • {feedback.word_count} words extracted
              </p>
            </div>

            <div className="text-right">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-xl border border-blue-200 bg-blue-50 text-navy-900 font-bold text-2xl">
                <span>{attempt.resume_score} / 100</span>
              </div>
              <p className="text-xs text-slate-500 mt-1">Resume matching score</p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 my-5">
            {Object.entries(feedback.breakdown || {}).map(([key, item]) => (
              <div key={key} className="bg-slate-50 border border-slate-200 rounded-lg p-3.5">
                <p className="text-xs font-medium text-slate-500">{item.label || key}</p>
                <p className="text-lg font-bold text-navy-900 mt-1">
                  {item.score} <span className="text-xs font-normal text-slate-500">/ {item.max}</span>
                </p>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-5">
            <FeedbackSection title="Strong Points" items={feedback.strong_points} />
            <FeedbackSection title="Weak Points" items={feedback.weak_points} />
            <FeedbackSection title="Education Detected" items={feedback.education_detected} />
            <FeedbackSection title="Internship & Experience Detected" items={feedback.experience_detected} />
            <FeedbackSection title="Certifications Detected" items={feedback.certifications_detected} />
            <FeedbackSection
              title="Project Experience Assessment"
              items={[feedback.project_experience_assessment, ...(feedback.project_evidence || [])].filter(Boolean)}
            />
            <FeedbackSection title="Skills to Improve" items={feedback.skills_to_improve} />
            <FeedbackSection title="Improvement Suggestions" items={feedback.improvement_suggestions} />
            <FeedbackSection title="Resume Formatting Improvements" items={feedback.resume_formatting_improvements} />
            <FeedbackSection title="Domain-Specific Learning Recommendations" items={feedback.domain_learning_recommendations} />
            <FeedbackSection title="Recommended Projects" items={feedback.recommended_projects} />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-5">
            <SkillList title="Matched Domain Skills" skills={feedback.skills_found} />
            <SkillList
              title="Missing Technical Skills"
              skills={feedback.missing_skills || feedback.missing_recommended_skills}
            />
            <SkillList title="Suggested Technologies to Learn" skills={feedback.suggested_technologies_to_learn} />
          </div>

          {error && (
            <div className="mt-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="mt-6 pt-5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-start gap-2.5 text-xs text-slate-600 max-w-xl">
              <ShieldCheck className="w-5 h-5 text-navy-700 shrink-0 mt-0.5" />
              <span>
                <strong>Exam Proctoring Notice:</strong> Starting the test enables fullscreen mode, tab-switch, and window visibility monitoring. Exiting the exam or closing the browser marks the attempt as <strong>TERMINATED</strong>.
              </span>
            </div>
            <button
              type="button"
              disabled={startingAptitude}
              onClick={handleStartAptitude}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-60"
            >
              <span>{startingAptitude ? 'Starting Aptitude Test...' : 'Start Aptitude Test'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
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
              e.target.value = ''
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
            <span>{loading ? 'Analyzing Resume...' : 'Analyze Resume'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>
  )
}

function FeedbackSection({ title, items = [] }) {
  return (
    <div className="border border-slate-200 rounded-lg p-4">
      <h3 className="text-sm font-semibold text-navy-900 mb-2">{title}</h3>
      {items.length ? (
        <ul className="space-y-2 text-sm text-slate-700 list-disc pl-4">
          {items.map((item, index) => <li key={`${title}-${index}`}>{item}</li>)}
        </ul>
      ) : (
        <p className="text-xs text-slate-500">No specific items detected.</p>
      )}
    </div>
  )
}

function SkillList({ title, skills = [] }) {
  return (
    <div className="border border-slate-200 rounded-lg p-4">
      <h3 className="text-sm font-semibold text-navy-900 mb-2">{title}</h3>
      <div className="flex flex-wrap gap-1.5">
        {skills.length ? skills.map((skill) => (
          <span
            key={`${title}-${skill}`}
            className="px-2.5 py-1 rounded-md text-xs font-medium bg-blue-50 text-navy-900 border border-blue-200"
          >
            {skill}
          </span>
        )) : <p className="text-xs text-slate-500">No items detected.</p>}
      </div>
    </div>
  )
}
