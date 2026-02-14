import time
from typing import List, Dict, Any
from rich import print as rprint
import pandas as pd

try:
    from jobspy import scrape_jobs
except ImportError:
    scrape_jobs = None

try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None

def fetch_results(query: str, source_type: str = "jobspy", limit: int = 10) -> List[Dict[str, Any]]:
    """
    Fetches job results. 
    source_type="jobspy": uses LinkedIn/Indeed via JobSpy.
    source_type="ats": uses DuckDuckGo to find ATS pages.
    """
    if source_type == "jobspy":
        return fetch_jobspy(query, limit)
    elif source_type == "ats":
        return fetch_ats_search(query, limit)
    return []

def fetch_jobspy(query_str: str, limit: int) -> List[Dict[str, Any]]:
    if scrape_jobs is None:
        rprint("[bold red]Error: python-jobspy not installed.[/bold red]")
        return []

    # Parse "Role|Location" format from plan_queries
    if "|" in query_str:
        search_term, location = query_str.split("|", 1)
    else:
        search_term, location = query_str, ""

    rprint(f"  [JobSpy] Searching term='{search_term}' loc='{location}'...")
    
    try:
        jobs_df = scrape_jobs(
            site_name=["linkedin", "indeed", "glassdoor"],
            search_term=search_term,
            location=location,
            results_wanted=max(5, limit), # JobSpy minimal batch
            hours_old=72,
            country_indeed='USA',
            verbose=0
        )
        if jobs_df is None or jobs_df.empty:
            return []
            
        rprint(f"  [JobSpy] Found {len(jobs_df)} results.")
        # Ensure we return list of dicts
        return jobs_df.to_dict(orient='records')
        
    except Exception as e:
        rprint(f"[red]JobSpy Error: {e}[/red]")
        return []

def fetch_ats_search(query: str, limit: int) -> List[Dict[str, Any]]:
    """
    Uses DuckDuckGo to search for ATS pages directly.
    """
    if DDGS is None:
        rprint("[bold red]Error: duckduckgo_search not installed.[/bold red]")
        return []

    rprint(f"  [ATS Search] Query: '{query}'")
    results = []
    try:
        with DDGS() as ddgs:
            # DDG returns: {'title':..., 'href':..., 'body':...}
            ddg_results = list(ddgs.text(query, max_results=limit))
            
        for res in ddg_results:
            # Normalize to match expected schema for parser
            results.append({
                'title': res.get('title'),
                'company': extract_company_from_title(res.get('title')), # Heuristic
                'location': 'Unknown', # Parsing needed later
                'job_url': res.get('href'),
                'description': res.get('body'),
                'site': 'ats-search',
                'date_posted': '' # Unknown
            })
            
        rprint(f"  [ATS Search] Found {len(results)} links.")
        return results
    except Exception as e:
        rprint(f"[red]ATS Search Error: {e}[/red]")
        return []

def extract_company_from_title(title: str) -> str:
    # Heuristics for "Role at Company - Location" or "Company - Role"
    if not title: return "Unknown"
    
    # "Software Engineer at Google"
    if " at " in title:
        return title.split(" at ")[-1].strip()
    
    # "Google - Software Engineer"
    if " - " in title:
        parts = title.split(" - ")
        # Usually company is first? Or last? 
        # ATS titles often: "Role - Company" or "Role | Company"
        # Let's guess the shorter part is the company?
        return parts[0] if len(parts[0]) < len(parts[1]) else parts[1]
        
    return "Unknown"

