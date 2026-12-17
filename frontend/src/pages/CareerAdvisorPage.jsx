import { useEffect, useState } from 'react'
import { Bot, Send, Trash2, User } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { advisorService, getApiErrorMessage } from '../services/api'
import ErrorBanner from '../components/common/ErrorBanner'

const SUGGESTED_PROMPTS = [
  'Which companies hire AIML freshers?',
  'Which job roles suit my branch?',
  'What skills should I learn next?',
  'How can I improve my resume?',
  'Which project should I build for my portfolio?',
  'What interview questions should I prepare?',
]

export default function CareerAdvisorPage() {
  const { user } = useAuth()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [includeResume, setIncludeResume] = useState(false)
  const [aiConsent, setAiConsent] = useState(Boolean(user?.ai_processing_consent))
  const [followUps, setFollowUps] = useState([])
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadHistory() {
      try {
        const hist = await advisorService.history('default')
        setMessages(hist || [])
      } catch (err) {
        setError(getApiErrorMessage(err, 'Failed to load chat history.'))
      }
    }
    loadHistory()
  }, [])

  const sendMessage = async (textToSend) => {
    const clean = (textToSend ?? input).trim()
    if (!clean) return
    setError('')
    setSending(true)
    if (!textToSend) setInput('')
    try {
      const res = await advisorService.chat({
        message: clean,
        session_id: 'default',
        include_resume_context: includeResume,
        ai_consent: aiConsent,
      })
      setMessages((prev) => [...prev, res.user_message, res.assistant_message])
      setFollowUps(res.follow_up_questions || [])
    } catch (err) {
      setError(getApiErrorMessage(err, 'Career Advisor could not respond.'))
    } finally {
      setSending(false)
    }
  }

  const handleClear = async () => {
    try {
      await advisorService.clear('default')
      setMessages([])
      setFollowUps([])
    } catch (err) {
      setError(getApiErrorMessage(err, 'Could not clear chat.'))
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">AI Career Advisor</h1>
          <p className="text-sm text-slate-600">
            Grounded in your student profile, verified job listings, and authorized resume analysis.
          </p>
        </div>
        <button type="button" onClick={handleClear} className="btn-secondary !text-xs">
          <Trash2 className="h-3.5 w-3.5" />
          Clear Conversation
        </button>
      </div>

      <div className="card-surface p-4 flex flex-wrap items-center gap-6 text-xs text-slate-700">
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            checked={aiConsent}
            onChange={(e) => setAiConsent(e.target.checked)}
            className="rounded border-slate-300 text-blue-600"
          />
          <span>Use Google Gemini AI (requires explicit consent & API key; otherwise uses local grounded advisor)</span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            checked={includeResume}
            onChange={(e) => setIncludeResume(e.target.checked)}
            className="rounded border-slate-300 text-blue-600"
          />
          <span>Include my latest authorized resume audit context</span>
        </label>
      </div>

      <ErrorBanner message={error} />

      <div className="flex flex-wrap gap-2">
        {SUGGESTED_PROMPTS.map((q) => (
          <button
            key={q}
            type="button"
            onClick={() => sendMessage(q)}
            disabled={sending}
            className="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:border-blue-300 hover:bg-blue-50 transition-colors"
          >
            {q}
          </button>
        ))}
      </div>

      <div className="card-surface flex flex-col h-[520px]">
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-center text-slate-500 max-w-md mx-auto">
              <Bot className="h-10 w-10 text-blue-600 mb-3" />
              <p className="font-semibold text-slate-800">Ask CareerConnect AI Advisor</p>
              <p className="mt-1 text-xs">
                Click a starter question above or ask anything about roles for your branch, missing skills, resume gaps, or interview prep.
              </p>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {msg.role === 'assistant' && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-navy-950 text-white">
                  <Bot className="h-4 w-4" />
                </div>
              )}
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-100 text-slate-800'
                }`}
              >
                {msg.content}
              </div>
              {msg.role === 'user' && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-blue-100 text-blue-700">
                  <User className="h-4 w-4" />
                </div>
              )}
            </div>
          ))}
        </div>

        {followUps.length > 0 && (
          <div className="border-t border-slate-100 bg-slate-50 px-4 py-2 text-xs text-slate-600">
            <span className="font-semibold">Suggested follow-ups: </span>
            {followUps.join(' · ')}
          </div>
        )}

        <form
          onSubmit={(e) => {
            e.preventDefault()
            sendMessage()
          }}
          className="border-t border-slate-200 p-3 flex gap-2"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about roles, eligibility, missing skills, or resume strategy..."
            className="flex-1 rounded-xl border border-slate-200 px-4 py-2.5 text-sm focus:border-blue-500 focus:outline-none"
          />
          <button type="submit" disabled={sending || !input.trim()} className="btn-primary">
            <Send className="h-4 w-4" />
            {sending ? 'Sending...' : 'Send'}
          </button>
        </form>
      </div>
    </div>
  )
}
