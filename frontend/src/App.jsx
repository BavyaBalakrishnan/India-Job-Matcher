import { useState } from 'react';
import ResumeUpload from './components/ResumeUpload.jsx';
import ProfileCard from './components/ProfileCard.jsx';
import JobList from './components/JobList.jsx';
import { uploadResume, fetchJobs } from './api.js';

const INDIAN_CITIES = [
  'India', 'Bangalore', 'Mumbai', 'Delhi NCR', 'Hyderabad',
  'Pune', 'Chennai', 'Kolkata', 'Ahmedabad', 'Remote',
];

export default function App() {
  const [profile, setProfile] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [loadingResume, setLoadingResume] = useState(false);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const [error, setError] = useState('');
  const [location, setLocation] = useState('India');
  const [remoteOnly, setRemoteOnly] = useState(false);
  const [meta, setMeta] = useState({ query: '', location: '' });

  const runJobSearch = async (prof, loc, remote) => {
    setLoadingJobs(true);
    setError('');
    try {
      const data = await fetchJobs({ profile: prof, location: loc, remoteOnly: remote });
      setJobs(data.jobs || []);
      setMeta({ query: data.query, location: data.location });
      if (data.warning) setError(data.warning);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoadingJobs(false);
    }
  };

  const handleUpload = async (file) => {
    setLoadingResume(true);
    setError('');
    setJobs([]);
    try {
      const { profile: p } = await uploadResume(file);
      setProfile(p);
      const loc = (p.preferred_locations && p.preferred_locations[0]) || 'India';
      setLocation(loc);
      await runJobSearch(p, loc, remoteOnly);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoadingResume(false);
    }
  };

  const handleRefresh = () => {
    if (profile) runJobSearch(profile, location, remoteOnly);
  };

  return (
    <div className="min-h-full">
      <header className="max-w-6xl mx-auto px-6 pt-10 pb-6">
        <h1 className="text-3xl font-bold text-slate-900">
          🇮🇳 India Job Matcher
        </h1>
        <p className="text-slate-600 mt-1">
          Upload your resume → Gemini extracts your profile → we fetch & rank live jobs from India.
        </p>
      </header>

      <main className="max-w-6xl mx-auto px-6 pb-16 grid lg:grid-cols-[380px_1fr] gap-6">
        {/* LEFT */}
        <aside className="space-y-4">
          <ResumeUpload onUpload={handleUpload} loading={loadingResume} />
          {profile && <ProfileCard profile={profile} />}
        </aside>

        {/* RIGHT */}
        <section className="space-y-4">
          <div className="bg-white rounded-2xl border border-slate-100 p-4 flex flex-wrap items-center gap-3">
            <label className="text-sm text-slate-600">Location:</label>
            <select
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              className="border border-slate-200 rounded-lg px-3 py-1.5 text-sm bg-white"
            >
              {INDIAN_CITIES.map((c) => <option key={c}>{c}</option>)}
            </select>

            <label className="flex items-center gap-2 text-sm text-slate-600">
              <input
                type="checkbox"
                checked={remoteOnly}
                onChange={(e) => setRemoteOnly(e.target.checked)}
              />
              Remote only
            </label>

            <button
              onClick={handleRefresh}
              disabled={!profile || loadingJobs}
              className="ml-auto bg-brand-600 hover:bg-brand-700 disabled:opacity-50
                         text-white text-sm font-medium px-4 py-1.5 rounded-lg"
            >
              {loadingJobs ? 'Searching…' : 'Refresh jobs'}
            </button>
          </div>

          {error && (
            <div className="bg-amber-50 border border-amber-200 text-amber-800 text-sm rounded-xl p-3">
              {error}
            </div>
          )}

          <JobList
            jobs={jobs}
            loading={loadingJobs}
            query={meta.query}
            location={meta.location || location}
          />
        </section>
      </main>

      <footer className="text-center text-xs text-slate-400 pb-6">
        Built with FastAPI · Gemini · JSearch · Adzuna
      </footer>
    </div>
  );
}
