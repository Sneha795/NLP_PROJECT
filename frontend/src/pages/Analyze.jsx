import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { analysisAPI } from '../services/api'
import './Analyze.css'

const JD_MODES = [
  { id: 'upload', label: 'Upload JD', desc: 'Upload PDF or TXT job description' },
  { id: 'paste', label: 'Paste JD', desc: 'Paste job description text directly' },
  { id: 'generate', label: 'Company + Role', desc: 'AI generates JD from company & role' },
]

export default function Analyze() {
  const [jdMode, setJdMode] = useState('paste')
  const [resume, setResume] = useState(null)
  const [jdFile, setJdFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [company, setCompany] = useState('')
  const [role, setRole] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!resume) {
      setError('Please upload your resume (PDF or TXT).')
      return
    }

    const formData = new FormData()
    formData.append('resume', resume)
    formData.append('jd_mode', jdMode)

    if (jdMode === 'upload') {
      if (!jdFile) {
        setError('Please upload a job description file.')
        return
      }
      formData.append('jd_file', jdFile)
    } else if (jdMode === 'paste') {
      if (!jobDescription.trim()) {
        setError('Please paste the job description.')
        return
      }
      formData.append('job_description', jobDescription)
      formData.append('company', company || 'Custom Company')
      formData.append('role', role || 'Target Role')
    } else {
      if (!company.trim() || !role.trim()) {
        setError('Please enter both company name and role.')
        return
      }
      formData.append('company', company)
      formData.append('role', role)
    }

    setLoading(true)
    try {
      const res = await analysisAPI.analyze(formData)
      navigate(`/results/${res.data.id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container analyze-page">
      <h1 className="page-title">Resume Analysis</h1>
      <p className="page-subtitle">Upload your resume and provide job details for AI-powered analysis</p>

      {error && <div className="error-message">{error}</div>}

      <form onSubmit={handleSubmit}>
        <div className="glass-card analyze-section">
          <h2 className="section-header">Step 1: Upload Resume</h2>
          <div className="file-upload">
            <input
              type="file"
              accept=".pdf,.txt"
              onChange={(e) => setResume(e.target.files[0])}
              id="resume-upload"
            />
            <label htmlFor="resume-upload" className="file-label">
              {resume ? resume.name : 'Choose Resume (PDF or TXT)'}
            </label>
          </div>
        </div>

        <div className="glass-card analyze-section">
          <h2 className="section-header">Step 2: Job Description Input</h2>
          <div className="jd-mode-tabs">
            {JD_MODES.map((mode) => (
              <button
                key={mode.id}
                type="button"
                className={`jd-tab ${jdMode === mode.id ? 'active' : ''}`}
                onClick={() => setJdMode(mode.id)}
              >
                <strong>{mode.label}</strong>
                <span>{mode.desc}</span>
              </button>
            ))}
          </div>

          {jdMode === 'upload' && (
            <div className="file-upload">
              <input
                type="file"
                accept=".pdf,.txt"
                onChange={(e) => setJdFile(e.target.files[0])}
                id="jd-upload"
              />
              <label htmlFor="jd-upload" className="file-label">
                {jdFile ? jdFile.name : 'Choose JD File (PDF or TXT)'}
              </label>
            </div>
          )}

          {jdMode === 'paste' && (
            <>
              <div className="grid-2">
                <div className="form-group">
                  <label>Company Name (optional)</label>
                  <input value={company} onChange={(e) => setCompany(e.target.value)} placeholder="Google" />
                </div>
                <div className="form-group">
                  <label>Role (optional)</label>
                  <input value={role} onChange={(e) => setRole(e.target.value)} placeholder="Software Engineer" />
                </div>
              </div>
              <div className="form-group">
                <label>Job Description</label>
                <textarea
                  value={jobDescription}
                  onChange={(e) => setJobDescription(e.target.value)}
                  placeholder="Paste the full job description here..."
                  rows={8}
                />
              </div>
            </>
          )}

          {jdMode === 'generate' && (
            <div className="grid-2">
              <div className="form-group">
                <label>Company Name</label>
                <input value={company} onChange={(e) => setCompany(e.target.value)} placeholder="Google" required />
              </div>
              <div className="form-group">
                <label>Role</label>
                <input value={role} onChange={(e) => setRole(e.target.value)} placeholder="Software Engineer" required />
              </div>
            </div>
          )}
        </div>

        <button type="submit" className="btn btn-primary analyze-btn" disabled={loading}>
          {loading ? 'Analyzing Resume...' : 'Analyze Resume'}
        </button>
      </form>

      {loading && (
        <div className="analyzing-overlay">
          <div className="glass-card analyzing-card">
            <div className="loading-spinner" />
            <p>Running NLP pipeline, skill extraction, and AI analysis...</p>
          </div>
        </div>
      )}
    </div>
  )
}
