import { useEffect, useState } from 'react'
import { adminAPI } from '../services/api'
import { CategoryBarChart } from '../components/Charts'
import './Admin.css'

export default function Admin() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    adminAPI
      .stats()
      .then((res) => setStats(res.data))
      .catch(() => setError('Failed to load admin statistics'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="loading-spinner" />
  if (error) return <div className="container error-message">{error}</div>

  const companyChart = Object.fromEntries(
    (stats.most_analyzed_companies || []).map((c) => [c.name, c.count]),
  )
  const roleChart = Object.fromEntries((stats.most_searched_roles || []).map((r) => [r.name, r.count]))

  return (
    <div className="container admin-page">
      <h1 className="page-title">Admin Dashboard</h1>
      <p className="page-subtitle">Platform analytics and insights</p>

      <div className="grid-4 admin-stats">
        <div className="glass-card admin-stat">
          <span>Total Users</span>
          <strong>{stats.total_users}</strong>
        </div>
        <div className="glass-card admin-stat">
          <span>Total Analyses</span>
          <strong>{stats.total_analyses}</strong>
        </div>
        <div className="glass-card admin-stat">
          <span>Average ATS Score</span>
          <strong>{stats.average_ats_score}%</strong>
        </div>
        <div className="glass-card admin-stat">
          <span>Missing Skills Tracked</span>
          <strong>{stats.most_missing_skills?.length || 0}</strong>
        </div>
      </div>

      <div className="grid-2">
        <div className="glass-card">
          <h2 className="section-header">Most Analyzed Companies</h2>
          <CategoryBarChart data={companyChart} />
        </div>
        <div className="glass-card">
          <h2 className="section-header">Most Searched Roles</h2>
          <CategoryBarChart data={roleChart} />
        </div>
      </div>

      <div className="glass-card">
        <h2 className="section-header">Most Commonly Missing Skills</h2>
        <div className="missing-skills-list">
          {(stats.most_missing_skills || []).map((item) => (
            <div key={item.skill} className="missing-skill-row">
              <span>{item.skill}</span>
              <span className="count-badge">{item.count} times</span>
            </div>
          ))}
          {(!stats.most_missing_skills || stats.most_missing_skills.length === 0) && (
            <p className="empty-text">No data available yet</p>
          )}
        </div>
      </div>
    </div>
  )
}
