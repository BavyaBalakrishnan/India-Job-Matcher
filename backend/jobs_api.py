"""Fetch job listings from JSearch (RapidAPI) and Adzuna India."""
from __future__ import annotations

import os
from typing import Any

import httpx

JSEARCH_URL = "https://jsearch.p.rapidapi.com/search"
ADZUNA_URL = "https://api.adzuna.com/v1/api/jobs/in/search/1"

DEFAULT_TIMEOUT = 20.0


async def fetch_jobs(
    query: str,
    location: str = "India",
    remote_only: bool = False,
    limit: int = 25,
) -> list[dict[str, Any]]:
    """Aggregate jobs from all configured providers. Always returns a list."""
    results: list[dict[str, Any]] = []

    async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
        if os.getenv("RAPIDAPI_KEY"):
            try:
                results.extend(await _fetch_jsearch(client, query, location, remote_only))
            except Exception as exc:  # noqa: BLE001
                print(f"[jsearch] error: {exc}")

        if os.getenv("ADZUNA_APP_ID") and os.getenv("ADZUNA_APP_KEY"):
            try:
                results.extend(await _fetch_adzuna(client, query, location))
            except Exception as exc:  # noqa: BLE001
                print(f"[adzuna] error: {exc}")

    # De-dupe by (title, company)
    seen: set[tuple[str, str]] = set()
    unique: list[dict[str, Any]] = []
    for job in results:
        key = ((job.get("title") or "").lower(), (job.get("company") or "").lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(job)

    return unique[:limit]


# ---------- JSearch (LinkedIn + Naukri + Indeed aggregator) ----------

async def _fetch_jsearch(
    client: httpx.AsyncClient,
    query: str,
    location: str,
    remote_only: bool,
) -> list[dict[str, Any]]:
    full_query = f"{query} in {location}" if location and "remote" not in query.lower() else query
    params = {
        "query": full_query,
        "page": "1",
        "num_pages": "1",
        "country": "in",
        "date_posted": "month",
    }
    if remote_only:
        params["work_from_home"] = "true"

    headers = {
        "X-RapidAPI-Key": os.environ["RAPIDAPI_KEY"],
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }
    resp = await client.get(JSEARCH_URL, params=params, headers=headers)
    resp.raise_for_status()
    data = resp.json().get("data", []) or []

    jobs: list[dict[str, Any]] = []
    for j in data:
        loc_parts = [j.get("job_city"), j.get("job_state"), j.get("job_country")]
        loc = ", ".join([p for p in loc_parts if p]) or "India"
        jobs.append({
            "id": f"jsearch-{j.get('job_id')}",
            "title": j.get("job_title"),
            "company": j.get("employer_name"),
            "location": loc,
            "remote": bool(j.get("job_is_remote")),
            "employment_type": j.get("job_employment_type"),
            "description": j.get("job_description") or "",
            "url": j.get("job_apply_link") or j.get("job_google_link"),
            "posted_at": j.get("job_posted_at_datetime_utc"),
            "source": j.get("job_publisher") or "JSearch",
            "salary": _format_salary(
                j.get("job_min_salary"),
                j.get("job_max_salary"),
                j.get("job_salary_currency") or "INR",
                j.get("job_salary_period"),
            ),
        })
    return jobs


# ---------- Adzuna India ----------

async def _fetch_adzuna(
    client: httpx.AsyncClient,
    query: str,
    location: str,
) -> list[dict[str, Any]]:
    params = {
        "app_id": os.environ["ADZUNA_APP_ID"],
        "app_key": os.environ["ADZUNA_APP_KEY"],
        "what": query,
        "where": location or "India",
        "results_per_page": 20,
        "content-type": "application/json",
    }
    resp = await client.get(ADZUNA_URL, params=params)
    resp.raise_for_status()
    items = resp.json().get("results", []) or []

    jobs: list[dict[str, Any]] = []
    for j in items:
        jobs.append({
            "id": f"adzuna-{j.get('id')}",
            "title": j.get("title"),
            "company": (j.get("company") or {}).get("display_name"),
            "location": (j.get("location") or {}).get("display_name") or "India",
            "remote": False,
            "employment_type": j.get("contract_time"),
            "description": j.get("description") or "",
            "url": j.get("redirect_url"),
            "posted_at": j.get("created"),
            "source": "Adzuna",
            "salary": _format_salary(
                j.get("salary_min"), j.get("salary_max"), "INR", "yearly"
            ),
        })
    return jobs


def _format_salary(lo, hi, currency: str, period: str | None) -> str | None:
    if not lo and not hi:
        return None
    cur = currency or ""
    per = f"/{period.lower()}" if period else ""
    if lo and hi:
        return f"{cur} {int(lo):,} – {int(hi):,}{per}"
    val = lo or hi
    return f"{cur} {int(val):,}{per}"
