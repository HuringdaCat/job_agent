from typing import List, Optional, Literal
from pydantic import BaseModel, Field

class SearchConfig(BaseModel):
    keywords: List[str]
    exclude_keywords: List[str] = Field(default_factory=list)
    locations: List[str]
    remote_policy: Literal["remote-only", "on-site", "remote-allowed"] = "remote-allowed"
    seniority: List[str] = Field(default_factory=list)

class DiscoveryConfig(BaseModel):
    sources: dict[str, bool] = Field(default_factory=dict)

class ScoringConfig(BaseModel):
    weights: dict[str, float] = Field(default_factory=dict)

class FilterConfig(BaseModel):
    companies: dict[str, List[str]] = Field(default_factory=lambda: {"allowlist": [], "blocklist": []})

class RunLimitsConfig(BaseModel):
    max_pages_per_source: int = 3
    max_jobs_total: int = 50
    delay_seconds: float = 2.0

class GoogleSheetSettings(BaseModel):
    enabled: bool = False
    credentials_file: str = "credentials.json"
    sheet_id: Optional[str] = None
    sheet_name: Optional[str] = None

class SinksConfig(BaseModel):
    sqlite: bool = True
    csv: bool = False
    notion: bool = False
    google_sheet: GoogleSheetSettings = Field(default_factory=GoogleSheetSettings)

class AppConfig(BaseModel):
    search: SearchConfig
    discovery: DiscoveryConfig
    scoring: ScoringConfig
    filters: FilterConfig
    run_limits: RunLimitsConfig
    sinks: SinksConfig
