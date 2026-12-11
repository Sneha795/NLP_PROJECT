import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { analysisAPI } from '../services/api'
import './History.css'

export default function History() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  const loadHistory = () => {
    setLoading(true)
    analysisAPI
      .history()
      .then((res) => setItems(res.data))
      .catch(() => setItems([]))
      .finally(() => setLoading(false))
  }

  useEffect(loadHistory, [])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this analysis?')) return
    await analysisAPI.delete(id)
    loadHistory()
  }

  const handleDownload = async (id, type) => {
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
    }
  }

  return (
    <div className="container history-page">
      <h1 className="page-title">Analysis History</h1>
      <p className="page-subtitle">View, download, or delete your previous resume analyses</p>

      {loading ? (
        <div className="loading-spinner" />
      ) : items.length === 0 ? (
        <div className="glass-card empty-history">
          <p>No analyses yet.</p>
          <Link to="/analyze" className="btn btn-primary">
            Start First Analysis
          </Link>
        </div>
      ) : (
        <div className="history-list">
          {items.map((item) => (
            <div key={item.id} className="glass-card history-item">
              <div className="history-info">
                <h3>{item.company}</h3>
                <p>{item.role}</p>
                <span className="history-date">
                  {item.created_at ? new Date(item.created_at).toLocaleString() : ''}
                </span>
              </div>
              <div className="history-scores">
                <span className="badge badge-success">{item.resume_match_score}% Match</span>
                <span className="badge badge-warning">{item.ats_score}% ATS</span>
                <span className="badge badge-success">{item.resume_strength}</span>
              </div>
              <div className="history-actions">
                <Link to={`/results/${item.id}`} className="btn btn-primary">
                  View
                </Link>
                <button className="btn btn-secondary" onClick={() => handleDownload(item.id, 'analysis')}>
                  PDF
                </button>
                <button className="btn btn-danger" onClick={() => handleDelete(item.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
