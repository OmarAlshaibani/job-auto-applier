import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { FiHome, FiUser, FiSearch, FiFileText, FiKey, FiSettings, FiLogOut } from 'react-icons/fi';

const links = [
  { to: '/', icon: FiHome, label: 'Dashboard' },
  { to: '/profile', icon: FiUser, label: 'Profile' },
  { to: '/jobs', icon: FiSearch, label: 'Job Search' },
  { to: '/applications', icon: FiFileText, label: 'Applications' },
  { to: '/credentials', icon: FiKey, label: 'Credentials' },
  { to: '/settings', icon: FiSettings, label: 'Settings' },
];

export default function Layout() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem('token');
    navigate('/login');
  };

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">Job Auto Applier</div>
        <nav className="sidebar-nav">
          {links.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            >
              <Icon /> {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-logout">
          <button className="sidebar-link" onClick={logout} style={{ width: '100%', border: 'none', background: 'none', cursor: 'pointer' }}>
            <FiLogOut /> Logout
          </button>
        </div>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
