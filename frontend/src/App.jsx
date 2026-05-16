import { useState } from 'react'
import { Briefcase, Code, User, ArrowRight, MessageSquare, Loader2, Sparkles, Send } from 'lucide-react'

function App() {
  const [resumeText, setResumeText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  
  // Results State
  const [candidate, setCandidate] = useState(null)
  const [jobs, setJobs] = useState([])
  const [clarifyingQuestion, setClarifyingQuestion] = useState(null)
  
  // Refinement State
  const [answer, setAnswer] = useState('')
  const [refining, setRefining] = useState(false)
  const [refinedReasoning, setRefinedReasoning] = useState(null)

  // Assuming local FastAPI runs on 8000, but in production Vercel routes it via root.
  // We'll use relative paths which Vercel will map to api/index.py
  // For local dev with Vite on 5173, we might need a full URL if CORS allows it, or a proxy.
  // Let's use the full URL for local dev fallback:
  const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
    ? 'http://127.0.0.1:8000' 
    : ''

  const handleRecommend = async (e) => {
    e.preventDefault()
    if (!resumeText.trim()) return

    setLoading(true)
    setError(null)
    setRefinedReasoning(null)
    setAnswer('')

    try {
      const res = await fetch(`${API_BASE}/recommend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resume_text: resumeText })
      })

      if (!res.ok) {
        const errData = await res.json()
        throw new Error(errData.detail || 'Failed to fetch recommendations')
      }

      const data = await res.json()
      setCandidate(data.candidate)
      setJobs(data.ranked_jobs)
      setClarifyingQuestion(data.clarifying_question)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleRefine = async (e) => {
    e.preventDefault()
    if (!answer.trim()) return

    setRefining(true)
    setError(null)

    try {
      const res = await fetch(`${API_BASE}/refine`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_text: resumeText,
          clarifying_question: clarifyingQuestion,
          candidate_answer: answer
        })
      })

      if (!res.ok) {
        const errData = await res.json()
        throw new Error(errData.detail || 'Failed to refine recommendations')
      }

      const data = await res.json()
      setJobs(data.ranked_jobs)
      setRefinedReasoning(data.reasoning)
    } catch (err) {
      setError(err.message)
    } finally {
      setRefining(false)
    }
  }

  return (
    <div className="min-h-screen p-4 md:p-8 font-sans">
      <div className="max-w-6xl mx-auto space-y-8">
        
        {/* Header */}
        <header className="text-center space-y-4 mb-12">
          <div className="inline-flex items-center justify-center p-3 bg-indigo-500/10 rounded-2xl mb-4 border border-indigo-500/20">
            <Sparkles className="w-8 h-8 text-indigo-400" />
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400">
            Smart Job Match Agent
          </h1>
          <p className="text-slate-400 max-w-2xl mx-auto text-lg">
            Paste your resume below. Our AI will semantically parse your experience, match you with top roles, and dynamically reason about your fit.
          </p>
        </header>

        {error && (
          <div className="bg-red-500/10 border border-red-500/50 text-red-200 p-4 rounded-xl text-center">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: Input */}
          <div className="lg:col-span-4 space-y-6">
            <div className="glass-panel p-6">
              <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <User className="w-5 h-5 text-indigo-400" />
                Your Resume
              </h2>
              <form onSubmit={handleRecommend} className="space-y-4">
                <textarea
                  className="w-full h-64 bg-slate-950/50 border border-slate-700/50 rounded-xl p-4 text-slate-300 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all resize-none"
                  placeholder="Paste your resume text here..."
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  required
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-400 hover:to-purple-500 text-white font-medium py-3 px-4 rounded-xl shadow-lg shadow-indigo-500/25 transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? (
                    <><Loader2 className="w-5 h-5 animate-spin" /> Analyzing...</>
                  ) : (
                    <><Sparkles className="w-5 h-5" /> Find Matches</>
                  )}
                </button>
              </form>
            </div>

            {/* Candidate Info Profile */}
            {candidate && (
              <div className="glass-panel p-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                <h3 className="text-lg font-semibold mb-4 border-b border-slate-700/50 pb-2">Parsed Profile</h3>
                <div className="space-y-3 text-sm">
                  <div>
                    <span className="text-slate-400 block mb-1">Experience</span>
                    <span className="font-medium text-slate-200">{candidate.experience_years} years</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block mb-1">Top Skills</span>
                    <div className="flex flex-wrap gap-2">
                      {candidate.skills.map((skill, i) => (
                        <span key={i} className="bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 px-2 py-1 rounded-md text-xs">
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Right Column: Results */}
          <div className="lg:col-span-8 space-y-6">
            
            {/* Clarifying Question Loop */}
            {clarifyingQuestion && (
              <div className="glass-panel p-6 border-indigo-500/30 bg-indigo-500/5 animate-in fade-in zoom-in-95 duration-500">
                <div className="flex items-start gap-4">
                  <div className="p-3 bg-indigo-500/20 rounded-full mt-1">
                    <MessageSquare className="w-5 h-5 text-indigo-400" />
                  </div>
                  <div className="flex-1 space-y-4">
                    <h3 className="text-lg font-semibold text-indigo-100">Let's refine your matches</h3>
                    <p className="text-slate-300 italic">"{clarifyingQuestion}"</p>
                    
                    {refinedReasoning && (
                      <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-200 p-4 rounded-xl text-sm leading-relaxed">
                        <strong className="block mb-1 text-emerald-400">Agent Note:</strong>
                        {refinedReasoning}
                      </div>
                    )}

                    <form onSubmit={handleRefine} className="flex gap-2">
                      <input
                        type="text"
                        value={answer}
                        onChange={(e) => setAnswer(e.target.value)}
                        placeholder="Type your answer..."
                        className="flex-1 bg-slate-950/50 border border-slate-700/50 rounded-xl px-4 py-2 text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all"
                        required
                      />
                      <button
                        type="submit"
                        disabled={refining}
                        className="bg-indigo-500 hover:bg-indigo-400 text-white px-4 py-2 rounded-xl transition-colors flex items-center justify-center disabled:opacity-50"
                      >
                        {refining ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-4 h-4" />}
                      </button>
                    </form>
                  </div>
                </div>
              </div>
            )}

            {/* Jobs List */}
            {jobs.length > 0 ? (
              <div className="space-y-4">
                <h2 className="text-2xl font-bold flex items-center gap-2 mb-6">
                  <Briefcase className="w-6 h-6 text-purple-400" />
                  Top Matched Roles
                </h2>
                {jobs.map((job, idx) => (
                  <div key={job.id} className="glass-panel p-6 hover:bg-slate-800/40 transition-colors animate-in fade-in slide-in-from-right-8" style={{animationDelay: `${idx * 100}ms`}}>
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <h3 className="text-xl font-bold text-slate-100">{job.title}</h3>
                        <p className="text-slate-400 text-sm mt-1">Score: {(job.similarity_score * 100).toFixed(1)}% Match</p>
                      </div>
                      <span className="bg-purple-500/10 text-purple-300 border border-purple-500/20 px-3 py-1 rounded-full text-xs font-medium">
                        ID: {job.id}
                      </span>
                    </div>
                    
                    <div className="bg-slate-950/50 rounded-xl p-4 border border-slate-800">
                      <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 flex items-center gap-2">
                        <Code className="w-4 h-4" /> Why you're a fit
                      </h4>
                      <p className="text-slate-300 text-sm leading-relaxed">
                        {job.explanation || "Reasoning pending..."}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              !loading && candidate === null && (
                <div className="h-full min-h-[400px] flex flex-col items-center justify-center text-slate-500 border-2 border-dashed border-slate-800 rounded-3xl p-8 text-center">
                  <Briefcase className="w-16 h-16 text-slate-700 mb-4" />
                  <h3 className="text-xl font-medium text-slate-400 mb-2">No matches yet</h3>
                  <p className="max-w-md">Paste your resume and hit "Find Matches" to discover your best career opportunities.</p>
                </div>
              )
            )}
          </div>

        </div>
      </div>
    </div>
  )
}

export default App
