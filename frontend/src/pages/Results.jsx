import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { analysisAPI } from '../services/api'
import { ScoreGauge, SkillPieChart, CategoryBarChart, CompletenessChart } from '../components/Charts'
import './Results.css'

function StrengthBadge({ strength }) {
  const cls =
    strength === 'Excellent'
      ? 'badge-success'
      : strength === 'Good'
        ? 'badge-warning'
        : 'badge-danger'
  return <span className={`badge ${cls}`}>{strength}</span>
}

export default function Results() {
  const { id } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [downloading, setDownloading] = useState('')

  useEffect(() => {
    analysisAPI
      .getById(id)
      .then((res) => setData(res.data))
      .catch(() => setError('Analysis not found'))
      .finally(() => setLoading(false))
  }, [id])

  const downloadReport = async (type) => {
    setDownloading(type)
    try {
      const res = await analysisAPI.downloadReport(id, type)
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `${type}-report.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch {
      alert('Download failed')
    } finally {
      setDownloading('')
    }
  }

  if (loading) return <div className="loading-spinner" />
  if (error || !data) return <div className="container error-message">{error}</div>

  const charts = data.charts || {}
  const improvements = data.resume_improvements || {}
  const interview = data.interview_questions || {}

  return (
    <div className="container results-page">
      <div className="results-header">
        <div>
          <h1 className="page-title">Analysis Results</h1>
          <p className="page-subtitle">
            {data.company} — {data.role}
          </p>
        </div>
        <div className="download-actions">
          <button className="btn btn-secondary" onClick={() => downloadReport('analysis')} disabled={!!downloading}>
            {downloading === 'analysis' ? 'Downloading...' : 'Analysis PDF'}
          </button>
          <button className="btn btn-secondary" onClick={() => downloadReport('roadmap')} disabled={!!downloading}>
            {downloading === 'roadmap' ? 'Downloading...' : 'Roadmap PDF'}
          </button>
          <button className="btn btn-secondary" onClick={() => downloadReport('improvements')} disabled={!!downloading}>
            {downloading === 'improvements' ? 'Downloading...' : 'Improvements PDF'}
          </button>
        </div>
      </div>

      <div className="grid-4 score-cards">
        <div className="glass-card score-card">
          <ScoreGauge score={data.resume_match_score} label="Resume Match" color="#10b981" />
        </div>
        <div className="glass-card score-card">
          <ScoreGauge score={data.ats_score} label="ATS Score" color="#4f46e5" />
        </div>
        <div className="glass-card score-card info-card">
          <span className="info-label">Resume Strength</span>
          <StrengthBadge strength={data.resume_strength} />
          <span className="info-label mt">Skill Match</span>
          <strong className="info-value">{data.skill_match_percentage}%</strong>
        </div>
        <div className="glass-card score-card info-card">
          <span className="info-label">Company</span>
          <strong>{data.company}</strong>
          <span className="info-label mt">Role</span>
          <strong>{data.role}</strong>
          <span className="info-label mt">Method</span>
          <span className="method-tag">{data.similarity_method}</span>
        </div>
      </div>

      <div className="grid-2 charts-section">
        <div className="glass-card">
          <h2 className="section-header">Skill Match Distribution</h2>
          <SkillPieChart matched={charts.skill_pie?.matched} missing={charts.skill_pie?.missing} />
        </div>
        <div className="glass-card">
          <h2 className="section-header">Keyword Coverage</h2>
          <ScoreGauge score={data.keyword_coverage || 0} label="Keywords Found" color="#06b6d4" />
          <div className="keyword-tags">
            {(data.important_keywords_missing || []).slice(0, 8).map((kw) => (
              <span key={kw} className="skill-tag skill-missing">
                {kw}
              </span>
            ))}
          </div>
        </div>
      </div>

      <div className="grid-2 charts-section">
        <div className="glass-card">
          <h2 className="section-header">Skill Categories</h2>
          <CategoryBarChart data={charts.skill_categories} />
        </div>
        <div className="glass-card">
          <h2 className="section-header">Resume Completeness</h2>
          <CompletenessChart data={charts.completeness} />
        </div>
      </div>

      <div className="grid-2">
        <div className="glass-card">
          <h2 className="section-header">Skills Present</h2>
          <div className="skill-list">
            {(data.skills_present || []).map((s) => (
              <span key={s} className="skill-tag skill-present">
                {s}
              </span>
            ))}
            {(!data.skills_present || data.skills_present.length === 0) && (
              <p className="empty-text">No matching skills found</p>
            )}
          </div>
        </div>
        <div className="glass-card">
          <h2 className="section-header">Skills Missing</h2>
          <div className="skill-list">
            {(data.skills_missing || []).map((s) => (
              <span key={s} className="skill-tag skill-missing">
                {s}
              </span>
            ))}
            {(!data.skills_missing || data.skills_missing.length === 0) && (
              <p className="empty-text">No missing skills — great job!</p>
            )}
          </div>
        </div>
      </div>

      <div className="glass-card section-block">
        <h2 className="section-header">Personalized Learning Roadmap</h2>
        <div className="roadmap-grid">
          {(data.learning_roadmap || []).map((item) => (
            <div key={item.skill} className="roadmap-card">
              <h3>{item.skill}</h3>
              <p>
                <strong>Difficulty:</strong> {item.difficulty}
              </p>
              <p>
                <strong>Time:</strong> {item.estimated_time}
              </p>
              <p>
                <strong>Resources:</strong>
              </p>
              <ul>
                {item.resources.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>

      <div className="glass-card section-block">
        <h2 className="section-header">Resume Improvements</h2>
        <div className="improvement-section">
          <h4>Weak Summary</h4>
          <p className="weak-text">{improvements.weak_summary}</p>
          <h4>Better Summary</h4>
          <p className="better-text">{improvements.better_summary}</p>
        </div>
        <div className="grid-2">
          <div>
            <h4>Project Rewrites</h4>
            <ul>{(improvements.project_rewrites || []).map((t, i) => <li key={i}>{t}</li>)}</ul>
          </div>
          <div>
            <h4>Experience Rewrites</h4>
            <ul>{(improvements.experience_rewrites || []).map((t, i) => <li key={i}>{t}</li>)}</ul>
          </div>
        </div>
        <div className="grid-2 mt">
          <div>
            <h4>Action Verbs</h4>
            <div className="skill-list">
              {(improvements.action_verbs || []).map((v) => (
                <span key={v} className="skill-tag skill-present">
                  {v}
                </span>
              ))}
            </div>
          </div>
          <div>
            <h4>Missing Achievements</h4>
            <ul>{(improvements.missing_achievements || []).map((t, i) => <li key={i}>{t}</li>)}</ul>
          </div>
        </div>
      </div>

      <div className="glass-card section-block">
        <h2 className="section-header">Project Suggestions</h2>
        <div className="project-grid">
          {(data.project_suggestions || []).map((p) => (
            <div key={p.title} className="project-card">
              <h3>{p.title}</h3>
              <p>{p.description}</p>
              <span className="skill-tag skill-present">{p.skills_used}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="glass-card section-block">
        <h2 className="section-header">Interview Preparation</h2>
        <div className="grid-2">
          {[
            ['HR Questions', interview.hr_questions],
            ['Technical Questions', interview.technical_questions],
            ['Coding Questions', interview.coding_questions],
            ['Behavioral Questions', interview.behavioral_questions],
          ].map(([title, questions]) => (
            <div key={title} className="interview-block">
              <h4>{title}</h4>
              <ol>{(questions || []).map((q, i) => <li key={i}>{q}</li>)}</ol>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
