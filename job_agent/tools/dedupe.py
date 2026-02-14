from typing import List, Set
from ..models import JobPosting

def deduplicate(new_jobs: List[JobPosting], seen_keys: Set[str]) -> List[JobPosting]:
    """
    Removes jobs that have already been seen based on job_key or canonical_url.
    Updates seen_keys in place.
    """
    unique_jobs = []
    for job in new_jobs:
        # Check primary key
        if job.job_key and job.job_key in seen_keys:
            continue
        
        # Check URL as secondary key (simple)
        if job.canonical_url and job.canonical_url in seen_keys:
             continue
             
        # New unique job
        unique_jobs.append(job)
        
        # Add to seen
        if job.job_key:
            seen_keys.add(job.job_key)
        if job.canonical_url:
            seen_keys.add(job.canonical_url)
            
    return unique_jobs
