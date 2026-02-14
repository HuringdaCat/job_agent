from typing import List
from ..models import JobPosting
from ..config.schema import ScoringConfig, SearchConfig

def score_job(job: JobPosting, scoring_config: ScoringConfig, search_config: SearchConfig) -> None:
    score = 0.0
    weights = scoring_config.weights
    reasons = []
    gaps = []
    
    # Title Match
    title_lower = job.title.lower()
    match_found = False
    for keyword in search_config.keywords:
        if keyword.lower() in title_lower:
            points = weights.get("title_match", 0.0)
            score += points
            reasons.append(f"Title match: '{keyword}' (+{points})")
            match_found = True
            break
    if not match_found:
        gaps.append("Title does not match primary keywords")
            
    # Seniority Match
    level_match = False
    for level in search_config.seniority:
        if level.lower() in title_lower:
            points = weights.get("seniority_match", 0.0)
            score += points
            reasons.append(f"Seniority match: '{level}' (+{points})")
            level_match = True
            break
    # Note: Not penalizing lack of seniority explicitly as it might be implicit

    # Remote Match
    # Normalize remote type check (simple heuristic)
    is_remote = "remote" in job.location.lower() or "remote" in title_lower
    
    if is_remote:
         points = weights.get("remote_match", 0.0)
         score += points
         reasons.append(f"Remote role (+{points})")
    
    # Policy check
    if search_config.remote_policy == "on-site" and is_remote:
        score -= 20
        gaps.append("Remote role violates 'on-site' policy")
    elif search_config.remote_policy == "remote-only" and not is_remote:
        score -= 50
        gaps.append("On-site role violates 'remote-only' policy")

    # Exclusions
    for bad_word in search_config.exclude_keywords:
        if bad_word.lower() in title_lower: # Check description in real app
            score = 0
            gaps.append(f"Contains excluded keyword: '{bad_word}'")
            job.recommended_action = "Skip"
            break
            
    # Normalize Score 0-100 (Assumes simple weights sum ~1-2, scaling to 100)
    # Heuristic: base weights sum to ~1.0. Let's multiply by 100.
    final_score = min(score * 100, 100)
    final_score = max(final_score, 0)
    
    job.fit_score = final_score
    job.fit_reasons = reasons
    job.gaps = gaps
    
    if job.recommended_action != "Skip":
        if final_score >= 80:
            job.recommended_action = "Apply"
        elif final_score >= 50:
            job.recommended_action = "Maybe"
        else:
            job.recommended_action = "Skip"
