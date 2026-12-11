import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { analysisAPI } from '../services/api'
import './Dashboard.css'

export default function Dashboard() {
  const { user } = useAuth()
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    analysisAPI
      .history()
      .then((res) => setHistory(res.data.slice(0, 3)))
      .catch(() => setHistory([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="container dashboard">
      <div className="dashboard-header">
        <div>
          <h1 className="page-title">Welcome, {user?.name?.split(' ')[0]} 👋</h1>
          <p className="page-subtitle">Prepare smarter for your dream placement</p>
        </div>
        <Link to="/analyze" className="btn btn-primary">
          + New Analysis
        </Link>
      </div>

      <div className="grid-3 dashboard-cards">
        <div className="glass-card stat-card">
          <span className="stat-label">Total Analyses</span>
          <span className="stat-value">{history.length > 0 ? history.length : '0'}</span>
        </div>
        <div className="glass-card stat-card">
          <span className="stat-label">Latest ATS Score</span>
          <span className="stat-value">{history[0]?.ats_score ?? '--'}%</span>
        </div>
        <div className="glass-card stat-card">
          <span className="stat-label">Resume Strength</span>
          <span className="stat-value small">{history[0]?.resume_strength ?? 'N/A'}</span>
        </div>
      </div>

      <div className="glass-card quick-actions">
        <h2 className="section-header">Quick Actions</h2>
        <div className="action-grid">
          <Link to="/analyze" className="action-item">
            <span>📄</span>
            <div>
              <strong>Upload Resume</strong>
              <p>Analyze against JD or company role</p>
            </div>
          </Link>
          <Link to="/history" className="action-item">
            <span>📋</span>
            <div>
              <strong>View History</strong>
              <p>Access previous analysis reports</p>
            </div>
          </Link>
          {user?.is_admin && (
            <Link to="/admin" className="action-item">
              <span>⚙️</span>
              <div>
                <strong>Admin Dashboard</strong>
                <p>View platform analytics</p>
              </div>
            </Link>
          )}
        </div>
      </div>

      <div className="glass-card">
        <h2 className="section-header">Recent Analyses</h2>
        {loading ? (
          <div className="loading-spinner" />
        ) : history.length === 0 ? (
          <p className="empty-state">No analyses yet. Start your first resume analysis!</p>
        ) : (
          <div className="recent-list">
            {history.map((item) => (
              <Link to={`/results/${item.id}`} key={item.id} className="recent-item">
                <div>
                  <strong>{item.company}</strong>
                  <span>{item.role}</span>
                </div>
                <div className="recent-scores">
                  <span className="badge badge-success">{item.resume_match_score}% Match</span>
                  <span className="badge badge-warning">{item.ats_score}% ATS</span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
