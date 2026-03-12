import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';
import { FiPlus, FiTrash2, FiShield } from 'react-icons/fi';
import api from '../api';

export default function Credentials() {
  const [creds, setCreds] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ platform: '', platform_url: '', email: '', password: '' });
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadCreds(); }, []);

  const loadCreds = async () => {
    try {
      const { data } = await api.get('/credentials/');
      setCreds(data);
    } catch {} finally { setLoading(false); }
  };

  const addCredential = async (e) => {
    e.preventDefault();
    try {
      await api.post('/credentials/', form);
      toast.success('Credential saved (encrypted)');
      setForm({ platform: '', platform_url: '', email: '', password: '' });
      setShowForm(false);
      loadCreds();
    } catch (err) {
      toast.error('Failed to save credential');
    }
  };

  const deleteCredential = async (id) => {
    if (!confirm('Delete this credential?')) return;
    try {
      await api.delete(`/credentials/${id}`);
      toast.success('Credential deleted');
      loadCreds();
    } catch { toast.error('Failed to delete'); }
  };

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  return (
    <div>
      <div className="page-header">
        <h1>Saved Credentials</h1>
        <p>Store your job platform login credentials securely (encrypted)</p>
      </div>

      <div className="card" style={{ background: '#eff6ff', borderColor: '#bfdbfe' }}>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <FiShield size={20} color="#2563eb" />
          <p style={{ fontSize: 14, color: '#1e40af' }}>
            All passwords are encrypted with AES-256 before storage. They are only decrypted when needed for auto-applying.
          </p>
        </div>
      </div>

      <div style={{ marginBottom: 16 }}>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          <FiPlus /> Add Credential
        </button>
      </div>

      {showForm && (
        <div className="card">
          <h2 className="card-title">Add Platform Credential</h2>
          <form onSubmit={addCredential}>
            <div className="form-row">
              <div className="form-group">
                <label>Platform</label>
                <select value={form.platform} onChange={update('platform')} required>
                  <option value="">Select platform</option>
                  <option value="linkedin">LinkedIn</option>
                  <option value="indeed">Indeed</option>
                  <option value="glassdoor">Glassdoor</option>
                  <option value="remoteok">RemoteOK</option>
                  <option value="arbeitnow">Arbeitnow</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div className="form-group">
                <label>Platform URL</label>
                <input value={form.platform_url} onChange={update('platform_url')} placeholder="https://linkedin.com" />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Email</label>
                <input type="email" value={form.email} onChange={update('email')} required placeholder="your@email.com" />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input type="password" value={form.password} onChange={update('password')} required placeholder="Your password" />
              </div>
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn btn-primary" type="submit">Save Credential</button>
              <button className="btn btn-secondary" type="button" onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      {loading ? (
        <div className="loading">Loading credentials...</div>
      ) : creds.length === 0 ? (
        <div className="empty-state">
          <h3>No credentials saved</h3>
          <p>Add your job platform login credentials to enable auto-applying</p>
        </div>
      ) : (
        <div className="card">
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Platform</th>
                  <th>URL</th>
                  <th>Email</th>
                  <th>Added</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {creds.map((cred) => (
                  <tr key={cred.id}>
                    <td style={{ fontWeight: 600, textTransform: 'capitalize' }}>{cred.platform}</td>
                    <td>{cred.platform_url || '-'}</td>
                    <td>{cred.email}</td>
                    <td>{cred.created_at ? new Date(cred.created_at).toLocaleDateString() : '-'}</td>
                    <td>
                      <button className="btn btn-danger" style={{ padding: '4px 10px', fontSize: 12 }} onClick={() => deleteCredential(cred.id)}>
                        <FiTrash2 /> Delete
                      </button>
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
