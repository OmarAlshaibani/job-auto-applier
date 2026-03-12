import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiSend, FiMessageSquare, FiAward, FiXCircle, FiClock, FiTrendingUp } from 'react-icons/fi';
import api from '../api';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [recentApps, setRecentApps] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [statsRes, appsRes] = await Promise.all([
        api.get('/applications/dashboard'),
        api.get('/applications/?limit=5'),
      ]);
      setStats(statsRes.data);
      setRecentApps(appsRes.data);
    } catch {
      // New user, no data yet
      setStats({ total_applications: 0, applied: 0, interviews: 0, offers: 0, rejected: 0, pending_follow_ups: 0 });
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading dashboard...</div>;

  const statCards = [
    { label: 'Total Applied', value: stats?.total_applications || 0, icon: FiSend, color: '#2563eb' },
    { label: 'Pending', value: stats?.applied || 0, icon: FiClock, color: '#8b5cf6' },
    { label: 'Interviews', value: stats?.interviews || 0, icon: FiMessageSquare, color: '#f59e0b' },
    { label: 'Offers', value: stats?.offers || 0, icon: FiAward, color: '#22c55e' },
    { label: 'Rejected', value: stats?.rejected || 0, icon: FiXCircle, color: '#ef4444' },
    { label: 'Follow-ups', value: stats?.pending_follow_ups || 0, icon: FiTrendingUp, color: '#06b6d4' },
  ];

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Your job application overview</p>
      </div>

      <div className="stats-grid">
        {statCards.map(({ label, value, icon: Icon, color }) => (
          <div className="stat-card" key={label}>
            <Icon size={24} color={color} style={{ marginBottom: 8 }} />
            <div className="stat-number" style={{ color }}>{value}</div>
            <div className="stat-label">{label}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <h2 className="card-title" style={{ margin: 0 }}>Recent Applications</h2>
          <Link to="/applications" className="btn btn-secondary">View All</Link>
        </div>

        {recentApps.length === 0 ? (
          <div className="empty-state">
            <h3>No applications yet</h3>
            <p>Start by <Link to="/profile">setting up your profile</Link> and <Link to="/jobs">searching for jobs</Link></p>
          </div>
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Job Title</th>
                  <th>Company</th>
                  <th>Platform</th>
                  <th>ATS Score</th>
                  <th>Status</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {recentApps.map((app) => (
                  <tr key={app.id}>
                    <td>{app.job?.title || 'N/A'}</td>
                    <td>{app.job?.company || 'N/A'}</td>
                    <td>{app.platform}</td>
                    <td>
                      {app.ats_score ? (
                        <span className={`ats-score ${app.ats_score >= 80 ? 'ats-high' : app.ats_score >= 50 ? 'ats-mid' : 'ats-low'}`}>
                          {Math.round(app.ats_score)}
                        </span>
                      ) : '-'}
                    </td>
                    <td><span className={`badge badge-${app.status}`}>{app.status}</span></td>
                    <td>{app.applied_date ? new Date(app.applied_date).toLocaleDateString() : '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div style={{ display: 'flex', gap: 12, marginTop: 20 }}>
        <Link to="/jobs" className="btn btn-primary"><FiSend /> Search & Apply to Jobs</Link>
        <Link to="/profile" className="btn btn-secondary">Complete Profile</Link>
      </div>
    </div>
  );
}
