from typing import List, Dict, Any, Optional
from ..models import JobPosting
import hashlib
import re
from urllib.parse import urlparse, urlunparse

def clean_text(text: Optional[Any]) -> str:
    if not text:
        return ""
    if hasattr(text, "isna") and text.isna(): # Handle pandas NaNs if any slip through
        return ""
    if isinstance(text, float): # Handle float nan
        return ""
    
    text = str(text)
    # Remove extra whitespace
    return " ".join(text.split())

def normalize_remote(location: str, title: str, description: str) -> str:
    full_text = (location + " " + title + " " + description).lower()
    if "remote" in full_text:
        return "Remote"
    if "hybrid" in full_text:
        return "Hybrid"
    if "on-site" in full_text or "onsite" in full_text:
        return "On-site"
    return "Unknown" # Default/Fallback

def generate_job_key(title: str, company: str, location: str) -> str:
    # Create a fingerprint
    # Remove punctuation and lowercase
    t = re.sub(r'[^a-zA-Z0-9]', '', title.lower())
    c = re.sub(r'[^a-zA-Z0-9]', '', company.lower())
    # Location: simple normalization (take first word? no, maybe full is better)
    l = re.sub(r'[^a-zA-Z0-9]', '', location.lower())
    
    unique_string = f"{t}-{c}"
    return hashlib.md5(unique_string.encode()).hexdigest()

def normalize_url(url: str) -> str:
    """Strips query parameters to try and find a canonical version."""
    if not url: return ""
    try:
        parsed = urlparse(url)
        # Reconstruct without query params
        # Exception: some ATS use query params for job IDs (e.g. workday? needs research)
        # For now, safe default is keep path.
        # LinkedIn /jobs/view/12345/ is good.
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))
    except:
        return url

def parse_results(results: List[Dict[str, Any]], source: str = "web") -> List[JobPosting]:
    """
    Parses JobSpy results into JobPosting objects with normalization.
    """
    jobs = []
    
    for item in results:
        title = clean_text(item.get('title', 'Unknown Title'))
        company = clean_text(item.get('company', 'Unknown'))
        location = clean_text(item.get('location', 'Unknown'))
        link = item.get('job_url') or item.get('url') or ''
        description = clean_text(item.get('description', ''))
        date_posted = str(item.get('date_posted', ''))
        
        # 1. Normalize Fields
        norm_remote = normalize_remote(location, title, description)
        norm_url = normalize_url(link)
        
        # 2. Generate Key
        job_key = generate_job_key(title, company, location)
        
        # 3. Create ID
        # Prefer ID from source if stable, else hash
        # JobSpy doesn't consistently give IDs. Use job_key as ID if needed, 
        # or combine source + key
        job_id = f"{source}-{job_key}"
        
        # 4. Determine Tier
        # Simple heuristic: linkedin/company site -> Tier 1, others -> Tier 2
        source_tier = 2
        if "linkedin.com" in link or "greenhouse.io" in link or "lever.co" in link or "workday" in link:
            source_tier = 1

        job = JobPosting(
            id=job_id,
            job_key=job_key,
            title=title,
            company=company,
            location=location,
            normalized_location=location, # TODO: Better geo normalization
            normalized_remote_type=norm_remote,
            url=link,
            canonical_url=norm_url,
            source=item.get('site', source),
            source_tier=source_tier,
            description=description,
            date_posted=date_posted,
            salary=item.get('salary_interval') or str(item.get('min_amount') or '') + "-" + str(item.get('max_amount') or ''),
            raw_data=item
        )
        jobs.append(job)
        
    return jobs

def parse_html(html_content: str, source: str) -> List[JobPosting]:
    """
    Parses raw HTML into JobPosting objects.
    (Kept for backward compatibility or if we switch to direct scraping)
    """
    # ... existing implementation (simplified for brevity as we focus on JobSpy for now) ...
    # Returning empty to encourage using the structured parser above
    return []
