import sqlite_utils
from typing import List, Set
from ..models import JobPosting
import os

DB_PATH = "data/jobs.db"

def initialize_db():
    if not os.path.exists("data"):
        os.makedirs("data")
        
    db = sqlite_utils.Database(DB_PATH)
    if "jobs" not in db.table_names():
        db["jobs"].create({
            "id": str,
            "job_key": str,
            "title": str,
            "company": str,
            "location": str,
            "url": str,
            "canonical_url": str,
            "source": str,
            "fit_score": float,
            "recommended_action": str,
            "seen_at": str,
            "status": str
        }, pk="id")
        # specific index on job_key for faster dup checks if we wanted
        db["jobs"].create_index(["job_key"])

def get_seen_ids() -> Set[str]:
    """Returns a set of seen IDs AND job_keys to seed the deduper."""
    if not os.path.exists(DB_PATH):
        return set()
    db = sqlite_utils.Database(DB_PATH)
    try:
        seen = set()
        for row in db["jobs"].rows:
            if row.get("id"): seen.add(row["id"])
            if row.get("job_key"): seen.add(row["job_key"])
            if row.get("canonical_url"): seen.add(row["canonical_url"])
        return seen
    except Exception:
        return set()

def save_jobs(jobs: List[JobPosting]):
    if not jobs:
        return
    db = sqlite_utils.Database(DB_PATH)
    
    # Batch convert to dicts
    records = []
    for job in jobs:
        records.append({
            "id": job.id,
            "job_key": job.job_key,
            "title": job.title,
            "company": job.company,
            "location": job.normalized_location or job.location,
            "url": job.url,
            "canonical_url": job.canonical_url,
            "source": job.source,
            "fit_score": job.fit_score,
            "recommended_action": job.recommended_action,
            "fit_reasons": ", ".join(job.fit_reasons),
            "gaps": ", ".join(job.gaps),
            "seen_at": job.seen_at.isoformat(),
            "status": "new"
        })

    # Upsert with alter=True to handle schema changes gracefully
    db["jobs"].upsert_all(records, pk="id", alter=True)

