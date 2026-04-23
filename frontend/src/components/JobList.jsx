export default function JobList({ jobs, loading, query, location }) {
  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-slate-100 p-10 text-center text-slate-500">
        🔎 Searching the best matches in <b>{location || 'India'}</b>…
      </div>
    );
  }

  if (!jobs?.length) {
    return (
      <div className="bg-white rounded-2xl border border-slate-100 p-10 text-center text-slate-500">
        Upload a resume to see jobs tailored for you.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <p className="text-sm text-slate-500">
        Showing <b>{jobs.length}</b> matches for <b>{query}</b> in <b>{location}</b>
      </p>
      {jobs.map((job) => <JobCard key={job.id} job={job} />)}
    </div>
  );
}

function JobCard({ job }) {
  const score = Math.max(0, Math.min(100, job.match_score ?? 0));
  const scoreColor =
    score >= 80 ? 'bg-emerald-100 text-emerald-700'
      : score >= 60 ? 'bg-amber-100 text-amber-700'
      : 'bg-slate-100 text-slate-600';

  return (
    <article className="bg-white rounded-2xl border border-slate-100 p-5 shadow-sm hover:shadow-md transition">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <h3 className="font-semibold text-slate-900 truncate">{job.title}</h3>
          <p className="text-sm text-slate-600">
            {job.company} · <span className="text-slate-500">{job.location}</span>
            {job.remote && <span className="ml-2 text-emerald-600 font-medium">· Remote</span>}
          </p>
        </div>
        <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${scoreColor}`}>
          {score}% match
        </span>
      </div>

      {job.reason && (
        <p className="text-sm text-slate-600 mt-2 italic">“{job.reason}”</p>
      )}

      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-3 text-xs text-slate-500">
        {job.salary && <span>💰 {job.salary}</span>}
        {job.employment_type && <span>🕒 {job.employment_type}</span>}
        {job.source && <span>📡 {job.source}</span>}
        {job.posted_at && <span>📅 {new Date(job.posted_at).toLocaleDateString()}</span>}
      </div>

      {job.url && (
        <a
          href={job.url}
          target="_blank"
          rel="noreferrer"
          className="inline-block mt-4 text-sm font-medium text-brand-600 hover:text-brand-700"
        >
          Apply now →
        </a>
      )}
    </article>
  );
}
