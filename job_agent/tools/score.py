from ..models import JobPosting
from ..config.schema import ScoringConfig, SearchConfig

def score_job(job: JobPosting, scoring_config: ScoringConfig, search_config: SearchConfig) -> float:
    score = 0.0
    weights = scoring_config.weights
    
    # Title Match
    title_lower = job.title.lower()
    for keyword in search_config.keywords:
        if keyword.lower() in title_lower:
            score += weights.get("title_match", 0.0)
            break
            
    # Seniority Match
    for level in search_config.seniority:
        if level.lower() in title_lower:
            score += weights.get("seniority_match", 0.0)
            break

    # Remote Match
    if "remote" in job.location.lower() or "remote" in title_lower:
         score += weights.get("remote_match", 0.0)

    # Penalize if not desired
    if search_config.remote_policy == "on-site" and "remote" in job.location.lower():
        score -= 0.5
    
    job.score = score
    job.reasoning = f"Scored {score:.2f} based on title, seniority, and location."
    return score
