export default function ProfileCard({ profile }) {
  if (!profile) return null;
  const {
    name, email, current_title, target_titles = [], skills = [],
    years_experience, preferred_locations = [], summary,
  } = profile;

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">{name || 'Your Profile'}</h2>
          {current_title && <p className="text-slate-600 mt-0.5">{current_title}</p>}
          {email && <p className="text-xs text-slate-400 mt-1">{email}</p>}
        </div>
        <span className="bg-brand-50 text-brand-700 text-xs font-medium px-3 py-1 rounded-full">
          {years_experience ?? 0} yrs exp
        </span>
      </div>

      {summary && <p className="text-sm text-slate-600 mt-4 leading-relaxed">{summary}</p>}

      <Section title="Target roles" items={target_titles} variant="solid" />
      <Section title="Skills" items={skills} />
      <Section title="Preferred locations" items={preferred_locations} variant="muted" />
    </div>
  );
}

function Section({ title, items, variant = 'outline' }) {
  if (!items?.length) return null;
  const base = 'text-xs px-2.5 py-1 rounded-full';
  const styles = {
    outline: 'border border-slate-200 text-slate-700 bg-white',
    solid:   'bg-brand-600 text-white',
    muted:   'bg-slate-100 text-slate-700',
  }[variant];
  return (
    <div className="mt-4">
      <h4 className="text-xs uppercase tracking-wider text-slate-500 mb-2">{title}</h4>
      <div className="flex flex-wrap gap-1.5">
        {items.map((it, i) => <span key={i} className={`${base} ${styles}`}>{it}</span>)}
      </div>
    </div>
  );
}
