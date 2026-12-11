import { Link } from 'react-router-dom'
import './Landing.css'

export default function Landing() {
  return (
    <div className="landing">
      <section className="hero container">
        <div className="hero-content">
          <span className="hero-badge">AI-Powered Placement Preparation</span>
          <h1>
            Optimize Your Resume for <span className="gradient-text">ATS Success</span>
          </h1>
          <p>
            PlacementAI analyzes your resume against job descriptions, identifies skill gaps,
            generates learning roadmaps, and helps you get shortlisted faster.
          </p>
          <div className="hero-actions">
            <Link to="/register" className="btn btn-primary">
              Start Free Analysis
            </Link>
            <Link to="/login" className="btn btn-secondary">
              Login
            </Link>
          </div>
        </div>
        <div className="hero-visual glass-card">
          <div className="score-preview">
            <div className="preview-score">88%</div>
            <div className="preview-label">Resume Match</div>
          </div>
          <div className="preview-stats">
            <div><strong>82%</strong><span>ATS Score</span></div>
            <div><strong>Excellent</strong><span>Strength</span></div>
            <div><strong>12</strong><span>Skills Found</span></div>
          </div>
        </div>
      </section>

      <section className="features container">
        <h2>Everything You Need to Get Placed</h2>
        <div className="grid-3">
          <div className="feature-card glass-card">
            <div className="feature-icon">📊</div>
            <h3>ATS Analysis</h3>
            <p>Get ATS compatibility scores using Sentence-BERT and TF-IDF cosine similarity.</p>
          </div>
          <div className="feature-card glass-card">
            <div className="feature-icon">🎯</div>
            <h3>Skill Gap Analysis</h3>
            <p>Identify missing skills and important keywords before you apply.</p>
          </div>
          <div className="feature-card glass-card">
            <div className="feature-icon">🗺️</div>
            <h3>Learning Roadmap</h3>
            <p>Personalized study plans with free resources for every missing skill.</p>
          </div>
          <div className="feature-card glass-card">
            <div className="feature-icon">✍️</div>
            <h3>Resume Improvements</h3>
            <p>AI-powered suggestions to rewrite summaries, projects, and bullet points.</p>
          </div>
          <div className="feature-card glass-card">
            <div className="feature-icon">💼</div>
            <h3>Project Suggestions</h3>
            <p>Build portfolio projects aligned with your target role requirements.</p>
          </div>
          <div className="feature-card glass-card">
            <div className="feature-icon">🎤</div>
            <h3>Interview Prep</h3>
            <p>Generate HR, technical, coding, and behavioral interview questions.</p>
          </div>
        </div>
      </section>
    </div>
  )
}
