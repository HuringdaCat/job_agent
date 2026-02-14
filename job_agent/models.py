from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime

class JobPosting(BaseModel):
    # Core Identity
    id: str # Unique ID (e.g. hash of canonical_url or source+id)
    title: str
    company: str
    location: str # Raw location as scraped
    url: str # Original URL found
    canonical_url: Optional[str] = None # Resolved canonical URL
    source: str
    source_tier: int = 2 # 1=ATS/Company, 2=Aggregator verified, 3=Aggregator unverified

    # Content
    description: Optional[str] = None
    date_posted: Optional[str] = None
    salary: Optional[str] = None
    
    # Normalized Fields
    normalized_location: Optional[str] = None
    normalized_remote_type: Optional[str] = None # Remote, Hybrid, On-site
    seniority: Optional[str] = None
    employment_type: Optional[str] = None # Full-time, etc.
    
    # Deduplication
    job_key: Optional[str] = None # Dedupe fingerprint
    dedupe_group: Optional[str] = None # ID of the group this job belongs to

    # Scoring & Analysis
    fit_score: float = 0.0
    fit_reasons: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)
    recommended_action: Literal["Apply", "Maybe", "Skip"] = "Maybe"
    
    # Internal
    raw_data: Optional[dict] = Field(default_factory=dict)
    seen_at: datetime = Field(default_factory=datetime.now)
