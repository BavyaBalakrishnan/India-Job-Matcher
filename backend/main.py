"""FastAPI entry point for the India Job Matcher app."""
from __future__ import annotations

from typing import Any

from dotenv import load_dotenv

load_dotenv()  # Load .env BEFORE importing modules that read env vars.

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from gemini_client import extract_profile, rank_jobs
from jobs_api import fetch_jobs
from resume_parser import ResumeParseError, extract_text

app = FastAPI(title="India Job Matcher", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Schemas ----------

class Profile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    current_title: str | None = None
    target_titles: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    years_experience: float = 0
    preferred_locations: list[str] = Field(default_factory=lambda: ["India"])
    education: str | None = None
    summary: str = ""


class JobsRequest(BaseModel):
    profile: Profile
    location: str | None = None
    remote_only: bool = False
    limit: int = 25


# ---------- Routes ----------

@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/upload-resume")
async def upload_resume(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename:
        raise HTTPException(400, "Missing filename.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "Empty file.")
    try:
        text = extract_text(file.filename, data)
    except ResumeParseError as exc:
        raise HTTPException(400, str(exc)) from exc

    if len(text) < 50:
        raise HTTPException(
            400,
            "Could not read enough text from your resume. Try a different file.",
        )

    try:
        profile = extract_profile(text)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, f"Gemini profile extraction failed: {exc}") from exc

    return {"profile": profile, "raw_text_chars": len(text)}


@app.post("/api/jobs")
async def jobs(req: JobsRequest) -> dict[str, Any]:
    profile = req.profile.model_dump()

    # Build search query from profile
    titles = profile.get("target_titles") or [profile.get("current_title") or "Software Engineer"]
    query = titles[0] if titles else "Software Engineer"

    location = req.location or (
        profile.get("preferred_locations", ["India"])[0]
        if profile.get("preferred_locations")
        else "India"
    )

    listings = await fetch_jobs(
        query=query,
        location=location,
        remote_only=req.remote_only,
        limit=max(5, min(req.limit, 50)),
    )

    if not listings:
        return {
            "query": query,
            "location": location,
            "count": 0,
            "jobs": [],
            "warning": (
                "No jobs returned. Make sure RAPIDAPI_KEY (and/or Adzuna keys) "
                "are set in backend/.env."
            ),
        }

    ranked = rank_jobs(profile, listings)
    return {
        "query": query,
        "location": location,
        "count": len(ranked),
        "jobs": ranked,
    }
