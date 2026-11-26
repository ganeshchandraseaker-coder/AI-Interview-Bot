import React, { useEffect, useRef, useState } from 'react'
import { Bot, User, Send, AlertCircle, MessageSquareText } from 'lucide-react'
import { api } from '../api'

export default function HrInterviewStage({ attempt, onAttemptUpdated }) {
  const [answer, setAnswer] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const chatEndRef = useRef(null)

  const messages = attempt.hr_messages || []
  const evaluations = attempt.hr_evaluations || []

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length])

  const handleSend = async (e) => {
    e.preventDefault()
    if (!answer.trim() || sending) return
    setSending(true)
    setError('')
    try {
      const updated = await api.submitHrAnswer(attempt.id, answer)
      setAnswer('')
      onAttemptUpdated(updated)
    } catch (err) {
      setError(err.message || 'Failed to submit HR answer.')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
      <div className="bg-navy-900 text-white px-6 py-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-navy-700 flex items-center justify-center">
            <MessageSquareText className="w-5 h-5 text-blue-200" />
          </div>
          <div>
            <h2 className="text-lg font-bold">Round 3: AI HR Interview</h2>
            <p className="text-xs text-blue-200">
              Domain: {attempt.domain} • Evaluates Relevance, Communication &amp; Clarity
            </p>
          </div>
        </div>

        <span className="px-3 py-1 rounded-full text-xs font-semibold bg-navy-800 border border-blue-400/30">
          Answered {evaluations.length} / 5 Questions
        </span>
      </div>

      <div className="p-6 bg-slate-50 h-[430px] overflow-y-auto space-y-4">
        {messages.map((msg, idx) => {
          const isBot = msg.role === 'assistant'
          return (
            <div key={idx} className={`flex items-start gap-3 ${isBot ? '' : 'justify-end'}`}>
              {isBot && (
                <div className="w-8 h-8 rounded-full bg-navy-900 text-white flex items-center justify-center shrink-0">
                  <Bot className="w-4 h-4" />
                </div>
              )}
              <div
                className={`max-w-2xl rounded-xl px-4 py-3 text-sm leading-relaxed shadow-sm ${
                  isBot
                    ? 'bg-white border border-slate-200 text-slate-800'
                    : 'bg-navy-900 text-white'
                }`}
              >
                {msg.content}
              </div>
              {!isBot && (
                <div className="w-8 h-8 rounded-full bg-blue-100 text-navy-900 flex items-center justify-center shrink-0">
                  <User className="w-4 h-4" />
                </div>
              )}
            </div>
          )
        })}

        {sending && (
          <div className="flex items-start gap-3">
            <div className="w-8 h-8 rounded-full bg-navy-900 text-white flex items-center justify-center shrink-0">
              <Bot className="w-4 h-4" />
            </div>
            <div className="bg-white border border-slate-200 rounded-xl px-4 py-3 text-sm text-slate-500">
              Evaluating your response and preparing the next question...
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      <form onSubmit={handleSend} className="p-4 bg-white border-t border-slate-200 space-y-3">
        {error && (
          <div className="p-2.5 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
        <div className="flex flex-col sm:flex-row gap-3">
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            rows={2}
            placeholder="Type your response clearly (include concrete examples from your projects or experience)..."
            className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-navy-700"
          />
          <button
            type="submit"
            disabled={sending || !answer.trim()}
            className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-navy-900 hover:bg-navy-700 text-white font-semibold text-sm disabled:opacity-50 shrink-0"
          >
            <Send className="w-4 h-4" />
            <span>{sending ? 'Sending...' : 'Submit Answer'}</span>
          </button>
        </div>
      </form>
    </div>
  )
}
