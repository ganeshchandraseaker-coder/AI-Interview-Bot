import React, { useEffect, useState } from 'react'
import {
  Download,
  RefreshCw,
  ShieldCheck,
  Eye,
  X,
  Users,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react'
import { api } from '../api'

export default function AdminDashboard({ onAttemptAuthorized }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedAttempt, setSelectedAttempt] = useState(null)
  const [authorizingId, setAuthorizingId] = useState('')

  const loadDashboard = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await api.getAdminDashboard()
      setData(res)
    } catch (err) {
      setError(err.message || 'Failed to load admin dashboard.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  const handleAuthorize = async (attemptId) => {
    setAuthorizingId(attemptId)
    try {
      const updated = await api.authorizeResume(attemptId)
      await loadDashboard()
      onAttemptAuthorized?.(updated)
      if (selectedAttempt?.id === attemptId) setSelectedAttempt(updated)
    } catch (err) {
      setError(err.message || 'Authorization failed.')
    } finally {
      setAuthorizingId('')
    }
  }

  const summary = data?.summary || {}
  const attempts = data?.attempts || []

  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className="inline-block text-xs font-semibold uppercase tracking-wider text-blue-700 bg-blue-50 px-2.5 py-1 rounded-md mb-1">
            Placement Cell Administration
          </span>
          <h2 className="text-2xl font-bold text-navy-900">Admin Results Dashboard</h2>
          <p className="text-sm text-slate-600">
            Monitor anonymous candidate attempts, round performance, proctoring violations, and export reports.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            onClick={loadDashboard}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
          <a
            href={api.getExportUrl('csv')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-navy-900 hover:bg-navy-700 text-white text-sm font-semibold"
          >
            <Download className="w-4 h-4" />
            <span>Export CSV</span>
          </a>
          <a
            href={api.getExportUrl('json')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-navy-800 text-navy-900 hover:bg-blue-50 text-sm font-semibold"
          >
            <Download className="w-4 h-4" />
            <span>Export JSON</span>
          </a>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700">{error}</div>
      )}

      {/* KPI Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
        {[
          { label: 'Total Attempts', value: summary.total_attempts ?? 0, icon: Users },
          { label: 'Resume screenings completed', value: summary.eligible_candidates ?? 0, icon: CheckCircle2 },
          { label: 'Aptitude Passed', value: `${summary.aptitude_passed ?? 0} / ${(summary.aptitude_passed ?? 0) + (summary.aptitude_failed ?? 0)}`, icon: CheckCircle2 },
          { label: 'Coding Passed', value: `${summary.coding_passed ?? 0} / ${(summary.coding_passed ?? 0) + (summary.coding_failed ?? 0)}`, icon: CheckCircle2 },
          { label: 'HR Passed', value: `${summary.hr_passed ?? 0} / ${(summary.hr_passed ?? 0) + (summary.hr_failed ?? 0)}`, icon: CheckCircle2 },
          { label: 'Final Pass / Terminated', value: `${summary.final_passed ?? 0} / ${summary.terminated_attempts ?? 0}`, icon: AlertTriangle },
        ].map((kpi) => {
          const Icon = kpi.icon
          return (
            <div key={kpi.label} className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
              <div className="flex items-center justify-between text-slate-500 mb-1">
                <span className="text-xs font-medium">{kpi.label}</span>
                <Icon className="w-4 h-4 text-navy-700" />
              </div>
              <div className="text-2xl font-bold text-navy-900">{kpi.value}</div>
            </div>
          )
        })}
      </div>

      {/* Results Table */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-base font-bold text-navy-900">Candidate Attempt Records</h3>
          <span className="text-xs text-slate-500">{attempts.length} record(s)</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600 text-xs uppercase border-b border-slate-200">
              <tr>
                <th className="px-4 py-3">Attempt ID</th>
                <th className="px-4 py-3">Domain</th>
                <th className="px-4 py-3">Resume</th>
                <th className="px-4 py-3">Aptitude</th>
                <th className="px-4 py-3">Coding</th>
                <th className="px-4 py-3">HR</th>
                <th className="px-4 py-3">Final Result</th>
                <th className="px-4 py-3">Violations</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {attempts.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-8 text-center text-slate-500">
                    No interview attempts recorded yet.
                  </td>
                </tr>
              ) : (
                attempts.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50/70">
                    <td className="px-4 py-3 font-mono text-xs font-semibold text-navy-900">{a.id}</td>
                    <td className="px-4 py-3 font-medium text-slate-800">{a.domain}</td>
                    <td className="px-4 py-3">{a.resume_score !== null ? `${a.resume_score}%` : '-'}</td>
                    <td className="px-4 py-3">{a.aptitude_score !== null ? `${a.aptitude_score}%` : '-'}</td>
                    <td className="px-4 py-3">{a.coding_score !== null ? `${a.coding_score}%` : '-'}</td>
                    <td className="px-4 py-3">{a.hr_score !== null ? `${a.hr_score}%` : '-'}</td>
                    <td className="px-4 py-3">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                          a.final_result === 'PASS'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : a.status === 'TERMINATED'
                            ? 'bg-amber-50 text-amber-800 border border-amber-200'
                            : a.final_result
                            ? 'bg-red-50 text-red-700 border border-red-200'
                            : 'bg-blue-50 text-blue-700 border border-blue-200'
                        }`}
                      >
                        {a.final_result || a.current_stage}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs">{a.violation_count}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => setSelectedAttempt(a)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded border border-slate-300 text-xs font-medium text-slate-700 hover:bg-slate-100"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>View</span>
                        </button>
                        {a.status === 'TERMINATED' && (
                          <button
                            type="button"
                            disabled={authorizingId === a.id}
                            onClick={() => handleAuthorize(a.id)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-navy-900 hover:bg-navy-700 text-white text-xs font-semibold"
                          >
                            <ShieldCheck className="w-3.5 h-3.5" />
                            <span>{authorizingId === a.id ? 'Unlocking...' : 'Authorize Resume'}</span>
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Detail Modal */}
      {selectedAttempt && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[85vh] overflow-y-auto p-6 shadow-xl border border-slate-200 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 className="text-lg font-bold text-navy-900">
                  Attempt {selectedAttempt.id} • {selectedAttempt.domain}
                </h3>
                <p className="text-xs text-slate-500">
                  Resume: {selectedAttempt.resume_filename} • Status: {selectedAttempt.status}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedAttempt(null)}
                className="p-1.5 rounded-lg hover:bg-slate-100 text-slate-500"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <div className="text-slate-500">Resume</div>
                <div className="text-base font-bold text-navy-900">{selectedAttempt.resume_score ?? '-'}%</div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <div className="text-slate-500">Aptitude</div>
                <div className="text-base font-bold text-navy-900">{selectedAttempt.aptitude_score ?? '-'}%</div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <div className="text-slate-500">Coding</div>
                <div className="text-base font-bold text-navy-900">{selectedAttempt.coding_score ?? '-'}%</div>
              </div>
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <div className="text-slate-500">AI HR</div>
                <div className="text-base font-bold text-navy-900">{selectedAttempt.hr_score ?? '-'}%</div>
              </div>
            </div>

            {selectedAttempt.hr_feedback?.feedback && (
              <div className="border border-slate-200 rounded-lg p-3.5 text-sm text-slate-700">
                <strong className="text-navy-900 block mb-1">HR Evaluation Summary</strong>
                {selectedAttempt.hr_feedback.feedback}
              </div>
            )}

            <div className="border border-slate-200 rounded-lg p-3.5">
              <strong className="text-sm text-navy-900 block mb-2">
                Proctoring Violation Log ({selectedAttempt.violations?.length || 0})
              </strong>
              {selectedAttempt.violations?.length ? (
                <ul className="space-y-1.5 text-xs text-slate-700">
                  {selectedAttempt.violations.map((v, idx) => (
                    <li key={idx} className="bg-slate-50 px-2.5 py-1.5 rounded border border-slate-200">
                      <span className="font-semibold text-red-700">{v.violation_type}</span> ({v.stage}) — {v.details}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-slate-500">No violations recorded.</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
