import { useRef, useState } from 'react';

export default function ResumeUpload({ onUpload, loading }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [fileName, setFileName] = useState('');

  const handleFile = (file) => {
    if (!file) return;
    setFileName(file.name);
    onUpload(file);
  };

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragOver(false);
        handleFile(e.dataTransfer.files?.[0]);
      }}
      className={`border-2 border-dashed rounded-2xl p-10 text-center transition
        ${dragOver ? 'border-brand-500 bg-brand-50' : 'border-slate-300 bg-white'}`}
    >
      <div className="text-5xl mb-3">📄</div>
      <h3 className="text-lg font-semibold text-slate-800">Upload your resume</h3>
      <p className="text-sm text-slate-500 mt-1">PDF, DOCX, or TXT — we'll find matching jobs in India.</p>

      <button
        disabled={loading}
        onClick={() => inputRef.current?.click()}
        className="mt-5 inline-flex items-center gap-2 bg-brand-600 hover:bg-brand-700 disabled:opacity-60
                   text-white font-medium px-5 py-2.5 rounded-lg shadow-sm transition"
      >
        {loading ? 'Analysing…' : 'Choose file'}
      </button>

      {fileName && (
        <p className="mt-3 text-xs text-slate-500">Selected: <span className="font-medium">{fileName}</span></p>
      )}

      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,.txt"
        className="hidden"
        onChange={(e) => handleFile(e.target.files?.[0])}
      />
    </div>
  );
}
