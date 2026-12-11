import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'
import './Charts.css'

const COLORS = ['#10b981', '#ef4444']

export function ScoreGauge({ score, label, color = '#4f46e5' }) {
  const radius = 70
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="gauge-container">
      <svg width="180" height="180" viewBox="0 0 180 180">
        <circle cx="90" cy="90" r={radius} fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="12" />
        <circle
          cx="90"
          cy="90"
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 90 90)"
          className="gauge-progress"
        />
        <text x="90" y="85" textAnchor="middle" fill="white" fontSize="28" fontWeight="800">
          {score}%
        </text>
        <text x="90" y="110" textAnchor="middle" fill="#94a3b8" fontSize="12">
          {label}
        </text>
      </svg>
    </div>
  )
}

export function SkillPieChart({ matched, missing }) {
  const data = [
    { name: 'Matched Skills', value: matched || 0 },
    { name: 'Missing Skills', value: missing || 0 },
  ]

  return (
    <div className="chart-wrapper">
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie data={data} cx="50%" cy="50%" innerRadius={55} outerRadius={85} paddingAngle={4} dataKey="value">
            {data.map((_, index) => (
              <Cell key={index} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip contentStyle={{ background: '#1e293b', border: 'none', borderRadius: 8 }} />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}

export function CategoryBarChart({ data }) {
  const entries = Object.entries(data || {})
  const max = Math.max(...entries.map(([, v]) => v), 1)

  return (
    <div className="bar-chart">
      {entries.map(([category, value]) => (
        <div key={category} className="bar-row">
          <span className="bar-label">{category}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(value / max) * 100}%` }} />
          </div>
          <span className="bar-value">{value}</span>
        </div>
      ))}
    </div>
  )
}

export function CompletenessChart({ data }) {
  return (
    <div className="completeness-chart">
      {Object.entries(data || {}).map(([section, value]) => (
        <div key={section} className="completeness-item">
          <div className="completeness-header">
            <span>{section.charAt(0).toUpperCase() + section.slice(1)}</span>
            <span>{value}%</span>
          </div>
          <div className="completeness-track">
            <div
              className="completeness-fill"
              style={{
                width: `${value}%`,
                background: value >= 80 ? '#10b981' : value >= 50 ? '#f59e0b' : '#ef4444',
              }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}
