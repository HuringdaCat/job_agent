from typing import List, Tuple
from ..config.schema import SearchConfig

def plan_queries(config: SearchConfig) -> List[Tuple[str, str]]:
    """
    Generate a list of (source_type, query) tuples.
    source_type: 'jobspy' (sourcing from aggregators) or 'ats' (google search for ATS)
    """
    queries = []
    
    # 1. JobSpy / Aggregators (LinkedIn, Indeed, etc)
    for role in config.keywords:
        for location in config.locations:
            term = role
            if config.remote_policy == "remote-only":
                term += " remote"
            
            # For JobSpy, we keep the query simple as we pass location separately
            # But the agent simply iterates strings. We'll format as "Role|Location" for JobSpy
            queries.append(("jobspy", f"{term}|{location}"))

    # 2. ATS / Canonical Search (via DuckDuckGo)
    # Target common ATS domains
    ats_domains = [
        "site:greenhouse.io", 
        "site:lever.co", 
        "site:ashbyhq.com", 
        "site:myworkdayjobs.com", 
        "site:smartrecruiters.com"
    ]
    
    for role in config.keywords:
        base_query = f'"{role}"'
        if config.remote_policy in ["remote-only", "remote-allowed"]:
             base_query += ' "remote"'
             
        # Create queries for each ATS domain
        # Combine some to save requests? No, specific is better.
        for ats in ats_domains:
             queries.append(("ats", f"{ats} {base_query}"))

    return queries
