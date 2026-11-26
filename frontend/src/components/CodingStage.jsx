import React, { useEffect, useState } from 'react'
import { Play, Send, CheckCircle2, XCircle, Info, ArrowRight, AlertCircle } from 'lucide-react'
import { api } from '../api'
import { requestExamFullscreen } from './ExamMonitor'

export default function CodingStage({ attempt, onAttemptUpdated }) {
  const questions = attempt.coding_questions || []
  const capabilities = attempt.coding_capabilities
  const [activeIdx, setActiveIdx] = useState(0)
  const [languages, setLanguages] = useState({})
  const [codes, setCodes] = useState({})
  const [sampleResults, setSampleResults] = useState({})
  const [running, setRunning] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [startingHr, setStartingHr] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!questions.length) return
    setLanguages((prev) => {
      const next = { ...prev }
      for (const q of questions) {
        if (!next[q.id]) next[q.id] = 'python'
      }
      return next
    })
    setCodes((prev) => {
      const next = { ...prev }
      for (const q of questions) {
        if (next[q.id] === undefined) next[q.id] = q.starter_code?.python || ''
      }
      return next
    })
  }, [questions])

  if (attempt.current_stage === 'HR_READY' && attempt.coding_feedback) {
    const fb = attempt.coding_feedback
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <span className="inline-block text-xs font-semibold uppercase text-emerald-800 bg-emerald-50 px-2.5 py-1 rounded-md mb-2">
              Round 2 Passed
            </span>
            <h2 className="text-xl font-bold text-navy-900">Coding Assessment Completed</h2>
            <p className="text-sm text-slate-600 mt-1">{fb.summary}</p>
          </div>
          <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl px-4 py-2 text-2xl font-bold flex items-center gap-2">
            <CheckCircle2 className="w-6 h-6" />
            <span>{attempt.coding_score}%</span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {fb.question_results?.map((qr) => (
            <div key={qr.question_id} className="border border-slate-200 rounded-lg p-4 bg-slate-50">
              <div className="flex items-center justify-between mb-1">
                <h3 className="font-semibold text-navy-900 text-sm">{qr.title}</h3>
                <span className="text-xs px-2 py-0.5 rounded bg-white border border-slate-200">
                  {qr.difficulty} • {qr.language.toUpperCase()}
                </span>
              </div>
              <p className="text-sm text-slate-700">
                Passed <strong>{qr.passed_count}</strong> of <strong>{qr.total_count}</strong> test cases ({qr.score}%)
              </p>
            </div>
          ))}
        </div>

        <div className="flex justify-end pt-2">
          <button
            type="button"
            disabled={startingHr}
            onClick={async () => {
              setStartingHr(true)
              try {
                await requestExamFullscreen()
                const updated = await api.startHr(attempt.id)
                onAttemptUpdated(updated)
              } catch (err) {
                setError(err.message || 'Could not start AI HR Interview.')
              } finally {
                setStartingHr(false)
              }
            }}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm"
          >
            <span>{startingHr ? 'Starting AI HR Interview...' : 'Start Round 3: AI HR Interview'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    )
  }

  const currentQ = questions[activeIdx]
  if (!currentQ) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-6 text-sm text-slate-600">
        Loading coding problems...
      </div>
    )
  }

  const currentLang = languages[currentQ.id] || 'python'
  const currentCode = codes[currentQ.id] ?? currentQ.starter_code?.[currentLang] ?? ''
  const currentRun = sampleResults[currentQ.id]

  const handleLanguageChange = (lang) => {
    setLanguages((prev) => ({ ...prev, [currentQ.id]: lang }))
    setCodes((prev) => ({
      ...prev,
      [currentQ.id]: currentQ.starter_code?.[lang] || '',
    }))
    setError('')
  }

  const handleRunSample = async () => {
    setRunning(true)
    setError('')
    try {
      const res = await api.runCodingSample(attempt.id, {
        question_id: currentQ.id,
        language: currentLang,
        code: currentCode,
      })
      setSampleResults((prev) => ({ ...prev, [currentQ.id]: res }))
    } catch (err) {
      setError(err.message || 'Failed to run sample tests.')
    } finally {
      setRunning(false)
    }
  }

  const handleSubmitAll = async () => {
    setSubmitting(true)
    setError('')
    try {
      const payload = questions.map((q) => ({
        question_id: q.id,
        language: languages[q.id] || 'python',
        code: codes[q.id] ?? q.starter_code?.[languages[q.id] || 'python'] ?? '',
      }))
      const updated = await api.submitCoding(attempt.id, payload)
      onAttemptUpdated(updated)
    } catch (err) {
      setError(err.message || 'Failed to submit coding round.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-5">
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-3.5 text-xs text-navy-900 flex items-start gap-2.5">
        <Info className="w-4 h-4 text-navy-700 shrink-0 mt-0.5" />
        <div>
          <strong>Local Evaluation Sandbox:</strong>{' '}
          {capabilities?.limitations ||
            'Code runs locally without paid compiler APIs. Python uses AST safety checks and a 3s timeout. Java and C require local JDK (javac/java) or GCC installed on the server.'}
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <span className="inline-block text-xs font-semibold uppercase text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-1">
              Round 2 • {attempt.domain} Coding Test (Passing: 60%)
            </span>
            <div className="flex flex-wrap gap-2 mt-2">
              {questions.map((q, idx) => (
                <button
                  key={q.id}
                  type="button"
                  onClick={() => setActiveIdx(idx)}
                  className={`px-3.5 py-2 rounded-lg text-sm font-semibold border transition-colors ${
                    idx === activeIdx
                      ? 'bg-navy-900 text-white border-navy-900'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  Q{idx + 1}: {q.title} ({q.difficulty})
                </button>
              ))}
            </div>
          </div>

          <button
            type="button"
            disabled={submitting}
            onClick={handleSubmitAll}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-60"
          >
            <Send className="w-4 h-4" />
            <span>{submitting ? 'Evaluating All Test Cases...' : 'Submit Coding Round'}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Problem Statement */}
          <div className="lg:col-span-5 space-y-4">
            <div>
              <div className="flex items-center justify-between mb-1">
                <h3 className="text-lg font-bold text-navy-900">{currentQ.title}</h3>
                <span
                  className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${
                    currentQ.difficulty === 'Easy'
                      ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      : 'bg-amber-50 text-amber-800 border border-amber-200'
                  }`}
                >
                  {currentQ.difficulty}
                </span>
              </div>
              <p className="text-sm text-slate-700 leading-relaxed">{currentQ.prompt}</p>
            </div>

            <div className="bg-slate-50 border border-slate-200 rounded-lg p-3.5 text-xs space-y-2">
              <div>
                <span className="font-semibold text-navy-900">Input Format: </span>
                <span className="text-slate-700">{currentQ.input_format}</span>
              </div>
              <div>
                <span className="font-semibold text-navy-900">Output Format: </span>
                <span className="text-slate-700">{currentQ.output_format}</span>
              </div>
            </div>

            <div className="space-y-2.5">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Sample Examples ({currentQ.total_test_cases} total test cases evaluated on submit)
              </h4>
              {currentQ.examples?.map((ex, i) => (
                <div key={i} className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs font-mono">
                  <div className="text-slate-500">Input:</div>
                  <pre className="text-slate-900 whitespace-pre-wrap mb-1.5">{ex.input}</pre>
                  <div className="text-slate-500">Output:</div>
                  <pre className="text-navy-900 font-semibold whitespace-pre-wrap">{ex.output}</pre>
                </div>
              ))}
            </div>
          </div>

          {/* Code Editor + Sample Output */}
          <div className="lg:col-span-7 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <label className="text-xs font-semibold text-slate-600">Language:</label>
                <select
                  value={currentLang}
                  onChange={(e) => handleLanguageChange(e.target.value)}
                  className="px-3 py-1.5 rounded-lg border border-slate-300 text-sm font-medium bg-white text-navy-900"
                >
                  <option value="python">Python (Local Sandbox)</option>
                  <option value="java">
                    Java {capabilities?.java?.supported ? '(Local JDK)' : '(JDK Not Installed)'}
                  </option>
                  <option value="c">
                    C {capabilities?.c?.supported ? '(Local GCC)' : '(GCC Not Installed)'}
                  </option>
                </select>
              </div>

              <button
                type="button"
                disabled={running}
                onClick={handleRunSample}
                className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-lg border border-navy-700 text-navy-900 hover:bg-blue-50 text-sm font-semibold disabled:opacity-50"
              >
                <Play className="w-4 h-4" />
                <span>{running ? 'Running...' : 'Run Sample Tests'}</span>
              </button>
            </div>

            <textarea
              value={currentCode}
              onChange={(e) =>
                setCodes((prev) => ({ ...prev, [currentQ.id]: e.target.value }))
              }
              spellCheck={false}
              rows={15}
              className="w-full font-mono text-sm p-4 rounded-xl bg-navy-950 text-slate-100 border border-navy-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />

            {error && (
              <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {currentRun && (
              <div className="border border-slate-200 rounded-xl p-4 bg-slate-50 space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-bold text-navy-900">Sample Test Case Results</h4>
                  {!currentRun.compile_error && (
                    <span className="text-xs font-semibold text-slate-700">
                      {currentRun.passed_count} / {currentRun.total_count} Passed
                    </span>
                  )}
                </div>

                {currentRun.compile_error ? (
                  <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900 font-mono whitespace-pre-wrap">
                    {currentRun.compile_error}
                  </div>
                ) : (
                  <div className="space-y-2">
                    {currentRun.results.map((r) => (
                      <div
                        key={r.case_number}
                        className={`p-3 rounded-lg border text-xs ${
                          r.passed
                            ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                            : 'bg-red-50 border-red-200 text-red-900'
                        }`}
                      >
                        <div className="flex items-center justify-between font-semibold mb-1">
                          <span>Sample Case #{r.case_number}</span>
                          <span className="inline-flex items-center gap-1">
                            {r.passed ? <CheckCircle2 className="w-3.5 h-3.5" /> : <XCircle className="w-3.5 h-3.5" />}
                            {r.passed ? 'PASS' : 'FAIL'}
                          </span>
                        </div>
                        <div className="font-mono space-y-0.5">
                          <div>Expected: {r.expected}</div>
                          <div>Actual: {r.actual || '(empty)'}</div>
                          {r.error && <div className="text-red-700">Error: {r.error}</div>}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
