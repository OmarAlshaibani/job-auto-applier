import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';
import { FiCpu, FiKey, FiRefreshCw, FiCheck, FiX, FiPlay } from 'react-icons/fi';
import api from '../api';

export default function Settings() {
  const [health, setHealth] = useState(null);
  const [aiSettings, setAiSettings] = useState(null);
  const [provider, setProvider] = useState('ollama');
  const [openaiKey, setOpenaiKey] = useState('');
  const [ollamaModel, setOllamaModel] = useState('');
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState(null);

  useEffect(() => {
    checkHealth();
    loadAISettings();
  }, []);

  const checkHealth = async () => {
    try {
      const { data } = await api.get('/health');
      setHealth(data);
    } catch {
      setHealth({ status: 'error', message: 'Cannot connect to backend' });
    }
  };

  const loadAISettings = async () => {
    try {
      const { data } = await api.get('/settings/ai');
      setAiSettings(data);
      setProvider(data.provider);
      setOllamaModel(data.ollama_model);
    } catch (err) {
      console.error('Failed to load AI settings:', err);
    }
  };

  const saveSettings = async () => {
    setSaving(true);
    try {
      await api.post('/settings/ai', {
        provider,
        openai_key: openaiKey,
        ollama_model: ollamaModel,
      });
      toast.success(`Switched to ${provider === 'openai' ? 'OpenAI API' : 'Ollama (Local)'}`);
      loadAISettings();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const testAI = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const { data } = await api.post('/ai/test');
      setTestResult({ success: true, message: data.message || 'AI is working!' });
      toast.success('AI connection successful!');
    } catch (err) {
      const msg = err.response?.data?.detail || 'AI test failed';
      setTestResult({ success: false, message: msg });
      toast.error(msg);
    } finally {
      setTesting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Settings</h1>
        <p>Configure your AI provider and application settings</p>
      </div>

      <div className="card" style={{ borderColor: health?.status === 'ok' ? '#22c55e40' : '#ef444440' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 className="card-title" style={{ margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{
              width: 12, height: 12, borderRadius: '50%',
              background: health?.status === 'ok' ? '#22c55e' : '#ef4444',
            }} />
            Backend Status
          </h2>
          <button className="btn btn-secondary" onClick={checkHealth}>
            <FiRefreshCw /> Refresh
          </button>
        </div>
        {health && (
          <p style={{ color: '#64748b', marginTop: 8, fontSize: 14 }}>
            {health.app} v{health.version} - {health.status === 'ok' ? 'Running' : 'Offline'}
          </p>
        )}
      </div>

      <div className="card">
        <h2 className="card-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <FiCpu /> AI Provider
        </h2>
        <p style={{ color: '#64748b', fontSize: 14, marginBottom: 16 }}>
          Choose between local Ollama (free, private) or OpenAI API (faster, cloud)
        </p>

        <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
          <button
            onClick={() => setProvider('ollama')}
            style={{
              flex: 1, padding: 16, borderRadius: 12, border: `2px solid ${provider === 'ollama' ? '#22c55e' : '#e2e8f0'}`,
              background: provider === 'ollama' ? '#f0fdf4' : 'white', cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <FiCpu size={20} color={provider === 'ollama' ? '#22c55e' : '#94a3b8'} />
              <strong style={{ color: provider === 'ollama' ? '#22c55e' : '#334155' }}>Ollama (Local)</strong>
            </div>
            <p style={{ fontSize: 12, color: '#64748b', margin: 0 }}>
              Free, runs on your machine, private. Requires Ollama installed.
            </p>
          </button>

          <button
            onClick={() => setProvider('openai')}
            style={{
              flex: 1, padding: 16, borderRadius: 12, border: `2px solid ${provider === 'openai' ? '#2563eb' : '#e2e8f0'}`,
              background: provider === 'openai' ? '#eff6ff' : 'white', cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <FiKey size={20} color={provider === 'openai' ? '#2563eb' : '#94a3b8'} />
              <strong style={{ color: provider === 'openai' ? '#2563eb' : '#334155' }}>OpenAI API</strong>
            </div>
            <p style={{ fontSize: 12, color: '#64748b', margin: 0 }}>
              Fast, cloud-based. Requires API key from platform.openai.com
            </p>
          </button>
        </div>

        {provider === 'ollama' && (
          <div className="form-group" style={{ marginBottom: 16 }}>
            <label>Ollama Model</label>
            <select value={ollamaModel} onChange={(e) => setOllamaModel(e.target.value)} style={{ width: '100%' }}>
              <option value="llama3.1:8b-instruct-q8_0">llama3.1:8b-instruct-q8_0 (Recommended)</option>
              <option value="llama3.1">llama3.1</option>
              <option value="llama3">llama3</option>
              <option value="mistral">mistral</option>
              <option value="codellama">codellama</option>
              <option value="gemma">gemma</option>
            </select>
            <p style={{ fontSize: 12, color: '#94a3b8', marginTop: 4 }}>
              Make sure Ollama is running: <code>ollama serve</code> in terminal
            </p>
          </div>
        )}

        {provider === 'openai' && (
          <div className="form-group" style={{ marginBottom: 16 }}>
            <label>OpenAI API Key</label>
            <input
              type="password"
              placeholder="sk-..."
              value={openaiKey}
              onChange={(e) => setOpenaiKey(e.target.value)}
              style={{ width: '100%' }}
            />
            {aiSettings?.openai_key_set && !openaiKey && (
              <p style={{ fontSize: 12, color: '#22c55e', marginTop: 4 }}>
                API key already saved. Enter new key to update.
              </p>
            )}
          </div>
        )}

        <div style={{ display: 'flex', gap: 12 }}>
          <button className="btn btn-primary" onClick={saveSettings} disabled={saving}>
            {saving ? 'Saving...' : 'Save Settings'}
          </button>
          <button className="btn btn-secondary" onClick={testAI} disabled={testing}>
            <FiPlay /> {testing ? 'Testing...' : 'Test AI Connection'}
          </button>
        </div>

        {testResult && (
          <div style={{
            marginTop: 16, padding: 12, borderRadius: 8,
            background: testResult.success ? '#f0fdf4' : '#fef2f2',
            border: `1px solid ${testResult.success ? '#22c55e40' : '#ef444440'}`,
            display: 'flex', alignItems: 'center', gap: 8,
          }}>
            {testResult.success ? <FiCheck color="#22c55e" /> : <FiX color="#ef4444" />}
            <span style={{ fontSize: 14, color: testResult.success ? '#15803d' : '#b91c1c' }}>
              {testResult.message}
            </span>
          </div>
        )}
      </div>

      <div className="card">
        <h2 className="card-title">How It Works</h2>
        <ol style={{ color: '#64748b', fontSize: 14, paddingLeft: 20, lineHeight: 2 }}>
          <li><strong>Complete your Profile</strong> - Add personal info, CV, photo, skills, and experience</li>
          <li><strong>Set Job Targets</strong> - Choose job titles, countries, salary range, and industries</li>
          <li><strong>Add Credentials</strong> - Save your login details for job platforms (encrypted)</li>
          <li><strong>Search for Jobs</strong> - AI matches jobs to your CV and ranks by compatibility</li>
          <li><strong>Apply with AI</strong> - Each application gets a tailored CV and cover letter</li>
          <li><strong>Track Everything</strong> - Monitor all applications, statuses, and follow-ups</li>
        </ol>
      </div>

      <div className="card">
        <h2 className="card-title">About</h2>
        <p style={{ color: '#64748b', fontSize: 14 }}>
          Job Auto Applier v1.0.0 - Automate your job search with AI-powered CV optimization,
          smart job matching, and multi-platform application tracking for Saudi Arabia jobs.
        </p>
      </div>
    </div>
  );
}
