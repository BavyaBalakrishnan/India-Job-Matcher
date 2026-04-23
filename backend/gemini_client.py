"""Gemini-powered profile extraction and job ranking."""
from __future__ import annotations

import json
import os
import re
from typing import Any

import google.generativeai as genai

_MODEL_NAME = "gemini-1.5-flash"
_configured = False


def _ensure_configured() -> None:
    global _configured
    if _configured:
        return
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment.")
    genai.configure(api_key=api_key)
    _configured = True


def _model() -> genai.GenerativeModel:
    _ensure_configured()
    return genai.GenerativeModel(_MODEL_NAME)


def _parse_json(text: str) -> Any:
    """Best-effort JSON parser tolerant of code fences and stray text."""
    if not text:
        raise ValueError("Empty response from model.")
    cleaned = text.strip()
    # Strip markdown fences
    fence = re.search(r"```(?:json)?\s*(.*?)```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1).strip()
    # Fall back to first {...} or [...] block
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        raise


# ---------- Profile extraction ----------

PROFILE_PROMPT = """You are a resume parser for an Indian job-matching app.
Extract a structured JSON profile from the resume text below.

Return ONLY valid JSON with this exact shape:
{
  "name": string | null,
  "email": string | null,
  "phone": string | null,
  "current_title": string | null,
  "target_titles": [string],          // 1-5 likely job titles to search for
  "skills": [string],                  // 5-20 hard/technical skills
  "years_experience": number,          // 0 if fresher
  "preferred_locations": [string],     // Indian cities; include "Remote" if applicable
  "education": string | null,
  "summary": string                    // 2-3 sentence pitch
}

Resume text:
\"\"\"
{resume_text}
\"\"\"
"""


def extract_profile(resume_text: str) -> dict[str, Any]:
    prompt = PROFILE_PROMPT.replace("{resume_text}", resume_text[:12000])
    resp = _model().generate_content(prompt)
    data = _parse_json(resp.text)
    if not isinstance(data, dict):
        raise ValueError("Profile response was not a JSON object.")
    # Normalise defaults
    data.setdefault("target_titles", [])
    data.setdefault("skills", [])
    data.setdefault("preferred_locations", ["India"])
    data.setdefault("years_experience", 0)
    if not data["preferred_locations"]:
        data["preferred_locations"] = ["India"]
    return data


# ---------- Job ranking ----------

RANK_PROMPT = """You are an expert tech recruiter for the Indian job market.
Given the candidate profile and a list of job postings, rank the BEST matches.

Return ONLY a JSON array. For EACH input job (referenced by its `id`), include:
[
  {
    "id": string,
    "match_score": number,   // 0-100
    "reason": string         // one short sentence explaining the fit
  }
]
Sort the array by match_score DESC. Do NOT invent jobs not in the input list.

CANDIDATE PROFILE:
{profile}

JOBS:
{jobs}
"""


def rank_jobs(profile: dict[str, Any], jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return jobs enriched with `match_score` and `reason`, sorted best-first."""
    if not jobs:
        return []

    # Send a compact view to keep token usage low
    compact = [
        {
            "id": j["id"],
            "title": j.get("title"),
            "company": j.get("company"),
            "location": j.get("location"),
            "description": (j.get("description") or "")[:600],
        }
        for j in jobs
    ]
    prompt = (
        RANK_PROMPT
        .replace("{profile}", json.dumps(profile, ensure_ascii=False))
        .replace("{jobs}", json.dumps(compact, ensure_ascii=False))
    )

    try:
        resp = _model().generate_content(prompt)
        ranked = _parse_json(resp.text)
        if not isinstance(ranked, list):
            raise ValueError("Ranking response was not a JSON array.")
    except Exception:
        # Graceful fallback — return jobs unranked with neutral score
        return [{**j, "match_score": 50, "reason": "Auto-listed (ranking unavailable)."} for j in jobs]

    score_map = {str(item.get("id")): item for item in ranked if isinstance(item, dict)}
    enriched: list[dict[str, Any]] = []
    for j in jobs:
        meta = score_map.get(str(j["id"]), {})
        enriched.append({
            **j,
            "match_score": int(meta.get("match_score", 50) or 50),
            "reason": meta.get("reason") or "Relevant to your profile.",
        })
    enriched.sort(key=lambda x: x["match_score"], reverse=True)
    return enriched
