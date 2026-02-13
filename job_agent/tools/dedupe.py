from typing import List, Set
from ..models import JobPosting

def deduplicate(new_jobs: List[JobPosting], seen_ids: Set[str]) -> List[JobPosting]:
    """
    Removes jobs that have already been seen based on their ID.
    """
    unique_jobs = []
    for job in new_jobs:
        if job.id not in seen_ids:
            unique_jobs.append(job)
            seen_ids.add(job.id) # Add to seen set for this run
    return unique_jobs
