# 🇮🇳 India Job Matcher

AI-powered job recommendation web app focused on the Indian job market.

**Flow:** Upload resume → Gemini extracts profile → Live jobs fetched from JSearch (LinkedIn / Naukri / Indeed) + Adzuna India → Gemini ranks them by fit.

---

## 🧱 Stack
- **Backend:** FastAPI · Gemini 1.5 Flash · pdfplumber / python-docx · httpx
- **Frontend:** React + Vite + Tailwind CSS
- **Job sources:** JSearch (RapidAPI) + Adzuna India

---

## 🔑 1. Get free API keys

| Key | Where | Required? |
|---|---|---|
| `GEMINI_API_KEY` | https://aistudio.google.com/app/apikey | ✅ Yes |
| `RAPIDAPI_KEY` (JSearch) | https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch | ✅ Yes (for jobs) |
| `ADZUNA_APP_ID` + `ADZUNA_APP_KEY` | https://developer.adzuna.com/ | ⬜ Optional |

---

## 🚀 2. Run the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env and paste your keys
uvicorn main:app --reload --port 8000
```

Backend runs at **http://localhost:8000** (docs at `/docs`).

---

## 🎨 3. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

The Vite dev server proxies `/api/*` → `http://localhost:8000`.

---

## 📡 API endpoints

| Method | Path | Body | Response |
|---|---|---|---|
| `GET`  | `/api/health` | – | `{status:"ok"}` |
| `POST` | `/api/upload-resume` | multipart `file` | `{profile, raw_text_chars}` |
| `POST` | `/api/jobs` | `{profile, location?, remote_only?, limit?}` | `{query, location, count, jobs[]}` |

---

## 🧠 How Gemini is used
1. **Profile extraction** — Resume text → strict JSON profile (skills, target titles, experience, locations).
2. **Job ranking** — Profile + raw job listings → each job gets `match_score` (0-100) + a one-line reason.

Both steps use `gemini-1.5-flash` to stay inside the free quota.

---

## 🛠️ Project structure
```
APP3/
├── backend/
│   ├── main.py            FastAPI app + routes
│   ├── resume_parser.py   PDF / DOCX / TXT → text
│   ├── gemini_client.py   Profile extraction + ranking
│   ├── jobs_api.py        JSearch + Adzuna India
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/{ResumeUpload,ProfileCard,JobList}.jsx
```

---

## 💡 Tips
- The free JSearch tier is **200 calls/month** — use the "Refresh jobs" button sparingly.
- If you see "No jobs returned", check that `RAPIDAPI_KEY` is set in `backend/.env`.
- Add more cities in `frontend/src/App.jsx` → `INDIAN_CITIES`.
