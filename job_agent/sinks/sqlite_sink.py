import sqlite_utils
from typing import List, Set
from ..models import JobPosting
import os

DB_PATH = "data/jobs.db"

def initialize_db():
    db = sqlite_utils.Database(DB_PATH)
    if "jobs" not in db.table_names():
        db["jobs"].create({
            "id": str,
            "title": str,
            "company": str,
            "location": str,
            "url": str,
            "source": str,
            "score": float,
            "seen_at": str,
            "status": str # new, applied, rejected
        }, pk="id")

def get_seen_ids() -> Set[str]:
    if not os.path.exists(DB_PATH):
        return set()
    db = sqlite_utils.Database(DB_PATH)
    try:
        return set([row["id"] for row in db["jobs"].rows])
    except Exception:
        return set()

def save_jobs(jobs: List[JobPosting]):
    if not jobs:
        return
    db = sqlite_utils.Database(DB_PATH)
    for job in jobs:
        # Upsert
        db["jobs"].upsert({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "url": job.url,
            "source": job.source,
            "score": job.score,
            "seen_at": job.seen_at.isoformat(),
            "status": "new"
        }, pk="id", alter=True)
