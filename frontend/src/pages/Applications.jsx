import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';
import { FiExternalLink, FiEdit2 } from 'react-icons/fi';
import api from '../api';

export default function Applications() {
  const [apps, setApps] = useState([]);
  const [filter, setFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);

  useEffect(() => { loadApps(); }, [filter]);

  const loadApps = async () => {
    setLoading(true);
    try {
      const params = filter ? `?status=${filter}` : '';
      const { data } = await api.get(`/applications/${params}`);
      setApps(data);
    } catch {} finally { setLoading(false); }
  };

  const updateStatus = async (appId, status) => {
    try {
      await api.put(`/applications/${appId}`, { status });
      toast.success(`Status updated to ${status}`);
      loadApps();
      setEditing(null);
    } catch { toast.error('Update failed'); }
  };

  const statuses = ['', 'applied', 'interview', 'offer', 'rejected', 'withdrawn'];

  return (
    <div>
      <div className="page-header">
        <h1>Application Tracker</h1>
        <p>Track all your job applications, credentials used, and statuses</p>
      </div>

      <div className="card" style={{ display: 'flex', gap: 8, flexWrap: 'wrap', padding: 16 }}>
        {statuses.map((s) => (
          <button
            key={s}
            className={`btn ${filter === s ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setFilter(s)}
            style={{ padding: '6px 14px', fontSize: 13 }}
          >
            {s || 'All'}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="loading">Loading applications...</div>
      ) : apps.length === 0 ? (
        <div className="empty-state">
          <h3>No applications {filter ? `with status "${filter}"` : 'yet'}</h3>
          <p>Go to Job Search to find and apply to jobs</p>
        </div>
      ) : (
        <div className="card">
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Job Title</th>
                  <th>Company</th>
                  <th>Platform</th>
                  <th>ATS Score</th>
                  <th>Status</th>
                  <th>Applied Date</th>
                  <th>Notes</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {apps.map((app) => (
                  <tr key={app.id}>
                    <td style={{ fontWeight: 600 }}>{app.job?.title || 'N/A'}</td>
                    <td>{app.job?.company || 'N/A'}</td>
                    <td>{app.platform}</td>
                    <td>
                      {app.ats_score ? (
                        <span className={`ats-score ${app.ats_score >= 80 ? 'ats-high' : app.ats_score >= 50 ? 'ats-mid' : 'ats-low'}`} style={{ width: 40, height: 40, fontSize: 13 }}>
                          {Math.round(app.ats_score)}
                        </span>
                      ) : '-'}
                    </td>
                    <td>
                      {editing === app.id ? (
                        <select onChange={(e) => updateStatus(app.id, e.target.value)} defaultValue={app.status} style={{ padding: '4px 8px', borderRadius: 6, border: '1px solid #e2e8f0' }}>
                          <option value="applied">Applied</option>
                          <option value="interview">Interview</option>
                          <option value="offer">Offer</option>
                          <option value="rejected">Rejected</option>
                          <option value="withdrawn">Withdrawn</option>
                        </select>
                      ) : (
                        <span className={`badge badge-${app.status}`}>{app.status}</span>
                      )}
                    </td>
                    <td>{app.applied_date ? new Date(app.applied_date).toLocaleDateString() : '-'}</td>
                    <td style={{ maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{app.notes || '-'}</td>
                    <td>
                      <div style={{ display: 'flex', gap: 4 }}>
                        {app.applied_url && (
                          <a href={app.applied_url} target="_blank" rel="noopener noreferrer" className="btn btn-secondary" style={{ padding: '4px 8px', fontSize: 12 }}>
                            <FiExternalLink />
                          </a>
                        )}
                        <button className="btn btn-secondary" style={{ padding: '4px 8px', fontSize: 12 }} onClick={() => setEditing(editing === app.id ? null : app.id)}>
                          <FiEdit2 />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
