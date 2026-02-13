from typing import List
from ..config.schema import SearchConfig

def plan_queries(config: SearchConfig) -> List[str]:
    """
    Generate a list of search queries based on the configuration.
    Example: "Software Engineer in London, UK"
    """
    queries = []
    for role in config.keywords:
        for location in config.locations:
            queries.append(f"{role} in {location}")
            # If remote is allowed/only, maybe add "Remote" to query
            if config.remote_policy in ["remote-only", "remote-allowed"]:
                 queries.append(f"{role} remote")
    
    return list(set(queries)) # Dedupe queries
