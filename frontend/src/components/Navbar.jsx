import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Navbar.css'

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <nav className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="navbar-brand">
          <span className="brand-icon">P</span>
          PlacementAI
        </Link>

        <div className="navbar-links">
          {isAuthenticated ? (
            <>
              <Link to="/dashboard">Dashboard</Link>
              <Link to="/analyze">Analyze</Link>
              <Link to="/history">History</Link>
              {user?.is_admin && <Link to="/admin">Admin</Link>}
              <span className="user-name">Hi, {user?.name?.split(' ')[0]}</span>
              <button className="btn btn-secondary nav-btn" onClick={handleLogout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register" className="btn btn-primary nav-btn">
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}
