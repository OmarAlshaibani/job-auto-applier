import { useState, useEffect, useRef } from 'react';
import toast from 'react-hot-toast';
import { FiSearch, FiExternalLink, FiZap, FiPlay, FiSquare, FiActivity, FiUser, FiCpu } from 'react-icons/fi';
import api from '../api';

export default function JobSearch() {
  const [keywords, setKeywords] = useState('');
  const [location, setLocation] = useState('');
  const [country, setCountry] = useState('Saudi Arabia');
  const [platform, setPlatform] = useState('all');
  const [jobs, setJobs] = useState([]);
  const [searching, setSearching] = useState(false);
  const [smartMode, setSmartMode] = useState(true);
  const [applying, setApplying] = useState({});
  const [autoApplying, setAutoApplying] = useState(false);
  const [workerStatus, setWorkerStatus] = useState(null);
  const [workerInterval, setWorkerInterval] = useState(30);
  const [profileLoaded, setProfileLoaded] = useState(false);
  const autoSearchDone = useRef(false);

  useEffect(() => {
    loadWorkerStatus();
    loadProfileAndSearch();
    const interval = setInterval(loadWorkerStatus, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadProfileAndSearch = async () => {
    try {
      const { data: profile } = await api.get('/profile/');
      const titles = profile.target_job_titles || '';
      const countries = profile.target_countries || 'Saudi Arabia';
      const city = profile.city || '';

      if (titles) {
        setKeywords(titles.split(',')[0].trim());
        setCountry(countries.split(',')[0].trim() || 'Saudi Arabia');
        if (city) setLocation(city);
        setProfileLoaded(true);

        if (!autoSearchDone.current) {
          autoSearchDone.current = true;
          await doSearch(titles.split(',')[0].trim(), city, countries.split(',')[0].trim() || 'Saudi Arabia', 'all', true);
        }
      } else {
        setProfileLoaded(true);
      }
    } catch {
      setProfileLoaded(true);
    }
  };

  const loadWorkerStatus = async () => {
    try {
      const { data } = await api.get('/worker/status');
      setWorkerStatus(data);
    } catch {}
  };

  const toggleWorker = async () => {
    try {
      if (workerStatus?.running) {
        await api.post('/worker/stop');
        toast.success('Auto-worker stopped');
      } else {
        await api.post(`/worker/start?interval=${workerInterval}`);
        toast.success(`Auto-worker started! Searching & applying every ${workerInterval} min`);
      }
      loadWorkerStatus();
    } catch { toast.error('Failed to toggle worker'); }
  };

  const doSearch = async (kw, loc, ctry, plat, smart) => {
    if (!kw) return;
    setSearching(true);
    try {
      const endpoint = smart ? '/jobs/smart-search' : '/jobs/search';
      const { data } = await api.post(endpoint, {
        keywords: kw, location: loc || '', country: ctry || 'Saudi Arabia', platform: plat || 'all',
      });
      setJobs(data);
      if (data.length > 0) {
        toast.success(`Found ${data.length} jobs${smart ? ' (AI-ranked by CV match)' : ''}`);
      }
    } catch { toast.error('Search failed'); }
    finally { setSearching(false); }
  };

  const search = () => {
    if (!keywords) return toast.error('Enter search keywords');
    doSearch(keywords, location, country, platform, smartMode);
  };

  const applyToJob = async (jobId) => {
    setApplying({ ...applying, [jobId]: true });
    try {
      await api.post(`/applications/apply/${jobId}`);
      toast.success('Applied! CV was tailored for ATS.');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Application failed');
    } finally { setApplying({ ...applying, [jobId]: false }); }
  };

  const autoApplyAll = async () => {
    setAutoApplying(true);
    try {
      const { data } = await api.post('/applications/auto-apply');
      toast.success(`Auto-applied to ${data.total} jobs!`);
      if (data.errors.length > 0) toast(`${data.errors.length} jobs had issues`, { icon: '!' });
    } catch { toast.error('Auto-apply failed'); }
    finally { setAutoApplying(false); }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return { bg: '#dcfce7', color: '#15803d', label: 'Excellent Match' };
    if (score >= 60) return { bg: '#dbeafe', color: '#1d4ed8', label: 'Good Match' };
    if (score >= 40) return { bg: '#fef3c7', color: '#b45309', label: 'Partial Match' };
    return { bg: '#fee2e2', color: '#b91c1c', label: 'Low Match' };
  };

  return (
    <div>
      <div className="page-header">
        <h1>Job Search</h1>
        <p>AI-powered smart search ranks jobs by compatibility with your CV</p>
      </div>

      {profileLoaded && keywords && (
        <div className="card" style={{ background: '#eff6ff', borderColor: '#bfdbfe', padding: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <FiUser color="#2563eb" />
            <span style={{ fontSize: 14, color: '#1e40af' }}>
              Auto-searched based on your profile: <strong>{keywords}</strong> in <strong>{country}</strong>
              {smartMode && ' -- AI ranked by CV compatibility'}
            </span>
          </div>
        </div>
      )}

      <div className="card" style={{ borderColor: workerStatus?.running ? '#22c55e40' : '#e2e8f0', background: workerStatus?.running ? '#f0fdf4' : 'white' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <h3 style={{ fontSize: 16, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 8 }}>
              <FiActivity color={workerStatus?.running ? '#22c55e' : '#94a3b8'} />
              Auto Search & Apply Worker
              <span style={{
                display: 'inline-block', width: 8, height: 8, borderRadius: '50%',
                background: workerStatus?.running ? '#22c55e' : '#94a3b8',
                animation: workerStatus?.running ? 'pulse 2s infinite' : 'none',
              }} />
            </h3>
            <p style={{ fontSize: 13, color: '#64748b', marginTop: 4 }}>
              {workerStatus?.running
                ? `Running -- searches & applies automatically every ${workerInterval} min`
                : 'Stopped -- start to auto-search and apply based on your profile targets'}
            </p>
            {workerStatus?.last_run && (
              <p style={{ fontSize: 12, color: '#94a3b8', marginTop: 2 }}>
                Last run: {new Date(workerStatus.last_run).toLocaleString()} | Found: {workerStatus.jobs_found} | Applied: {workerStatus.jobs_applied}
              </p>
            )}
          </div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            {!workerStatus?.running && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                <label style={{ fontSize: 12, color: '#64748b' }}>Interval (min):</label>
                <input type="number" min={5} max={120} value={workerInterval} onChange={(e) => setWorkerInterval(parseInt(e.target.value) || 30)}
                  style={{ width: 60, padding: '4px 8px', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: 13 }} />
              </div>
            )}
            <button className={`btn ${workerStatus?.running ? 'btn-danger' : 'btn-success'}`} onClick={toggleWorker}>
              {workerStatus?.running ? <><FiSquare /> Stop</> : <><FiPlay /> Start Auto-Apply</>}
            </button>
          </div>
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <h3 style={{ fontSize: 16, fontWeight: 600 }}>Search Jobs in Saudi Arabia</h3>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer', fontSize: 13 }}>
            <input type="checkbox" checked={smartMode} onChange={(e) => setSmartMode(e.target.checked)}
              style={{ width: 16, height: 16, accentColor: '#2563eb' }} />
            <FiCpu size={14} color={smartMode ? '#2563eb' : '#94a3b8'} />
            <span style={{ color: smartMode ? '#2563eb' : '#64748b', fontWeight: smartMode ? 600 : 400 }}>
              Smart Match (AI ranks by CV)
            </span>
          </label>
        </div>
        <p style={{ fontSize: 13, color: '#64748b', marginBottom: 12 }}>
          {smartMode
            ? 'Ollama analyzes your CV and scores each job by compatibility -- best matches shown first'
            : 'Searches Indeed SA, Bayt, LinkedIn + company career pages (Aramco, SABIC, NEOM, STC, etc.)'}
        </p>
        <div className="search-bar">
          <input placeholder="Job title, keywords..." value={keywords} onChange={(e) => setKeywords(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && search()} />
          <input placeholder="City (Riyadh, Jeddah...)" value={location} onChange={(e) => setLocation(e.target.value)} style={{ flex: 0.6 }} />
          <select value={platform} onChange={(e) => setPlatform(e.target.value)} style={{ flex: 0.5 }}>
            <option value="all">All (Job Boards + Companies)</option>
            <option value="companies">Company Websites Only</option>
            <option value="indeed_sa">Indeed Saudi Arabia</option>
            <option value="bayt">Bayt.com</option>
            <option value="linkedin_sa">LinkedIn SA</option>
            <option value="remoteok">RemoteOK</option>
            <option value="arbeitnow">Arbeitnow</option>
          </select>
          <button className="btn btn-primary" onClick={search} disabled={searching}>
            <FiSearch /> {searching ? (smartMode ? 'AI Matching...' : 'Searching...') : 'Search'}
          </button>
        </div>
      </div>

      {jobs.length > 0 && (
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <p style={{ color: '#64748b' }}>
            {jobs.length} jobs found{smartMode && jobs[0]?.ats_score ? ' -- sorted by CV compatibility' : ''}
          </p>
          <button className="btn btn-success" onClick={autoApplyAll} disabled={autoApplying}>
            <FiZap /> {autoApplying ? 'Auto-applying...' : 'Auto-Apply to Top Jobs'}
          </button>
        </div>
      )}

      {searching && jobs.length === 0 && (
        <div className="loading">
          {smartMode ? 'Searching & AI-matching jobs against your CV...' : 'Searching for jobs...'}
        </div>
      )}

      {jobs.map((job) => {
        const score = job.ats_score || 0;
        const scoreInfo = getScoreColor(score);
        return (
          <div className="job-card" key={job.id} style={{ borderLeft: score > 0 ? `4px solid ${scoreInfo.color}` : undefined }}>
            <div className="job-info" style={{ flex: 1 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <h3 style={{ margin: 0 }}>{job.title}</h3>
                {score > 0 && (
                  <span style={{
                    background: scoreInfo.bg, color: scoreInfo.color,
                    padding: '2px 10px', borderRadius: 20, fontSize: 12, fontWeight: 700, whiteSpace: 'nowrap',
                  }}>
                    {Math.round(score)}% {scoreInfo.label}
                  </span>
                )}
              </div>
              <div className="job-meta">
                <span>{job.company}</span>
                <span>{job.location || job.country}</span>
                <span style={{ background: '#f1f5f9', padding: '2px 8px', borderRadius: 4 }}>{job.platform}</span>
                {job.salary_min && <span>${job.salary_min.toLocaleString()}{job.salary_max ? ` - $${job.salary_max.toLocaleString()}` : ''}</span>}
              </div>
              {job.keywords && score > 0 && (
                <p style={{ fontSize: 12, color: '#64748b', marginTop: 4, fontStyle: 'italic' }}>{job.keywords}</p>
              )}
            </div>
            <div className="job-actions" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              {score > 0 && (
                <div style={{
                  width: 50, height: 50, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center',
                  background: scoreInfo.bg, color: scoreInfo.color, fontWeight: 800, fontSize: 16,
                }}>
                  {Math.round(score)}
                </div>
              )}
              <a href={job.url} target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
                <FiExternalLink /> View
              </a>
              <button className="btn btn-primary" onClick={() => applyToJob(job.id)} disabled={applying[job.id]}>
                {applying[job.id] ? 'Applying...' : 'Apply'}
              </button>
            </div>
          </div>
        );
      })}

      {!searching && jobs.length === 0 && profileLoaded && (
        <div className="empty-state">
          <h3>{keywords ? 'No jobs found' : 'Set your profile targets to auto-search'}</h3>
          <p>{keywords ? 'Try different keywords or platforms' : 'Go to Profile > Job Targeting Preferences and set your target job titles, then come back here'}</p>
        </div>
      )}
    </div>
  );
}
