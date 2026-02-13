from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class JobPosting(BaseModel):
    id: str # specific to source, e.g. "linkedin-123456"
    title: str
    company: str
    location: str
    url: str
    source: str
    description: Optional[str] = None
    date_posted: Optional[str] = None
    salary: Optional[str] = None
    raw_data: Optional[dict] = None
    
    # Internal fields
    score: float = 0.0
    reasoning: str = ""
    seen_at: datetime = Field(default_factory=datetime.now)
