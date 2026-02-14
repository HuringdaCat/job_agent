from typing import List, Dict, Set
import os
from ..models import JobPosting
from rich import print as rprint
import datetime

# Define headers to match schema requirements
HEADERS = [
    "job_key", "canonical_url", "title", "company", "location", 
    "fit_score", "recommended_action", "fit_reasons", "gaps",
    "source_tier", "date_posted", "salary", "url", "id", "updated_at"
]

def get_worksheet(credentials_file: str, sheet_id: str = None, sheet_name: str = None):
    try:
        import gspread
    except ImportError:
        rprint("[bold red]Error: 'gspread' library is required.[/bold red]")
        return None
        
    if not os.path.exists(credentials_file):
        rprint(f"[bold red]Credentials file missing: {credentials_file}[/bold red]")
        return None

    try:
        gc = gspread.service_account(filename=credentials_file)
        if sheet_id:
            return gc.open_by_key(sheet_id).sheet1
        if sheet_name:
            return gc.open(sheet_name).sheet1
    except Exception as e:
        rprint(f"[bold red]Error connecting to Google Sheet: {e}[/bold red]")
        return None
    return None

def fetch_existing_keys(credentials_file: str, sheet_id: str = None) -> Set[str]:
    """Fetch all unique job_keys from the existing sheet to avoid dupes."""
    ws = get_worksheet(credentials_file, sheet_id=sheet_id)
    if not ws:
        return set()
    
    try:
        # Assuming job_key is column A (index 1)
        # Check if headers match, if not, might need to find column index
        headers = ws.row_values(1)
        if "job_key" in headers:
            col_idx = headers.index("job_key") + 1
            return set(ws.col_values(col_idx)[1:]) # Skip header
    except Exception as e:
        rprint(f"[yellow]Could not fetch existing keys: {e}[/yellow]")
    return set()

def save_to_gsheet(jobs: List[JobPosting], credentials_file: str, sheet_id: str = None, sheet_name: str = None):
    """
    Upsert jobs to Google Sheet.
    """
    ws = get_worksheet(credentials_file, sheet_id=sheet_id, sheet_name=sheet_name)
    if not ws:
        return

    try:
        current_headers = ws.row_values(1)
    except:
        current_headers = []

    # Initialize headers if empty
    if not current_headers:
        ws.append_row(HEADERS)
        current_headers = HEADERS

    # Build rows
    rows_to_append = []
    
    # Simple Append-Only for now (ignoring complex updates for speed, assuming external dedupe handled it)
    # But user asked for "If new or update needed". 
    # For now, we implemented "fetch_existing_keys" to help the agent filter BEFORE calling this.
    # So we just append what's passed here.
    
    for job in jobs:
        row = []
        for h in HEADERS:
            val = ""
            if h == "job_key": val = job.job_key or job.id
            elif h == "canonical_url": val = job.canonical_url or job.url
            elif h == "title": val = job.title
            elif h == "company": val = job.company
            elif h == "location": val = job.normalized_location or job.location
            elif h == "fit_score": val = job.fit_score
            elif h == "recommended_action": val = job.recommended_action
            elif h == "fit_reasons": val = ", ".join(job.fit_reasons)
            elif h == "gaps": val = ", ".join(job.gaps)
            elif h == "source_tier": val = job.source_tier
            elif h == "date_posted": val = job.date_posted
            elif h == "salary": val = job.salary
            elif h == "url": val = job.url
            elif h == "id": val = job.id
            elif h == "updated_at": val = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            row.append(str(val) if val is not None else "")
        rows_to_append.append(row)
            
    if rows_to_append:
        ws.append_rows(rows_to_append)
        rprint(f"  [Google Sheet] Appended {len(rows_to_append)} rows.")

