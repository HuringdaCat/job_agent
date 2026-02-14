import typer
import yaml
import os
from typing import List, Optional, Set
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from .config.schema import AppConfig, SearchConfig
from .tools.web_search import plan_queries
from .tools.fetch import fetch_results
from .tools.parse import parse_results, parse_html
from .tools.dedupe import deduplicate
from .tools.score import score_job
from .sinks import sqlite_sink, csv_sink, notion_sink, gsheet_sink

app = typer.Typer()
console = Console()

def load_config(config_path: str) -> AppConfig:
    if not os.path.exists(config_path):
        rprint(f"[bold red]Config file not found: {config_path}[/bold red]")
        raise typer.Exit(code=1)
    
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)
    
    return AppConfig(**config_data)

@app.command()
def run(
    config_file: str = typer.Option("config.yaml", "--config", help="Path to config file"),
    location: Optional[str] = typer.Option(None, "--location", help="Override location (replaces config)"),
    remote_only: bool = typer.Option(False, "--remote-only", help="Force remote-only policy"),
    limit: Optional[int] = typer.Option(None, "--limit", help="Override max jobs total"),
):
    """
    Run the job agent to find, score, and save jobs.
    """
    rprint(f"[bold green]Starting Job Agent...[/bold green]")
    
    # 1. Load config
    try:
        config = load_config(config_file)
    except Exception as e:
        rprint(f"[bold red]Error loading config: {e}[/bold red]")
        raise typer.Exit(code=1)

    # 2. Apply Overrides
    if location:
        rprint(f"[yellow]Overriding location: {location}[/yellow]")
        config.search.locations = [location]
    
    if remote_only:
        rprint(f"[yellow]Overriding policy: remote-only[/yellow]")
        config.search.remote_policy = "remote-only"
        
    if limit:
        rprint(f"[yellow]Overriding max jobs limit: {limit}[/yellow]")
        config.run_limits.max_jobs_total = limit

    # 3. Initialize Sinks/DB & Load History
    seen_keys: Set[str] = set()
    
    if config.sinks.sqlite:
        sqlite_sink.initialize_db()
        # TODO: Update sqlite to store keys too, currently assumes get_seen_ids returns IDs
        # For now, we mix IDs and Keys in the same set for dedupe
        seen_keys.update(sqlite_sink.get_seen_ids())

    if config.sinks.google_sheet.enabled:
        gs = config.sinks.google_sheet
        try:
             sheet_keys = gsheet_sink.fetch_existing_keys(gs.credentials_file, gs.sheet_id)
             rprint(f"  Loaded {len(sheet_keys)} keys from Google Sheet.")
             seen_keys.update(sheet_keys)
        except Exception as e:
             rprint(f"[red]Failed to load keys from Google Sheet: {e}[/red]")

    rprint(f"Total known job keys: {len(seen_keys)}")

    # 4. Plan Queries
    queries = plan_queries(config.search)
    rprint(f"Planned {len(queries)} query tuples.")

    all_jobs = []
    
    # 5. Main Loop (Fetch -> Parse)
    for source_type, query in queries:
        if len(all_jobs) >= config.run_limits.max_jobs_total:
            rprint("[yellow]Hit max jobs limit.[/yellow]")
            break
            
        rprint(f"Searching: [bold]source={source_type} query='{query}'[/bold]")
        
        # Fetch
        max_res = 5 # small batch per query
        raw_results = fetch_results(query, source_type=source_type, limit=max_res)
        
        if not raw_results:
             continue

        # Parse & Normalize
        # If source is ATS search, our parser needs to be robust (we put basic info in fetch)
        jobs = parse_results(raw_results, source=source_type)
        rprint(f"  Parsed {len(jobs)} candidates.")
        
        # Dedupe immediately to save processing
        new_unique = deduplicate(jobs, seen_keys) # Updates seen_keys in place
        rprint(f"  {len(new_unique)} are new.")
        
        all_jobs.extend(new_unique)
        
    # 6. Score & Filter
    scored_jobs = []
    for job in all_jobs:
        score_job(job, config.scoring, config.search)
        
        # Company Filters
        allowlist = config.filters.companies.get('allowlist', [])
        blocklist = config.filters.companies.get('blocklist', [])
        
        if blocklist and any(b.lower() in job.company.lower() for b in blocklist):
            job.recommended_action = "Skip"
            job.gaps.append(f"Company '{job.company}' is in blocklist.")
        
        if allowlist and not any(a.lower() in job.company.lower() for a in allowlist):
             # If allowlist exists and company not in it, maybe skip or penalize?
             # Requirement says "allow/block lists". Usually allowlist implies "only these".
             if allowlist: # Only enforce if allowlist is not empty
                 job.recommended_action = "Skip"
                 job.gaps.append(f"Company '{job.company}' not in allowlist.")
        
        scored_jobs.append(job)

    # Sort: Apply > Maybe > Skip, then by Score desc
    def sort_key(j):
        priority = {"Apply": 3, "Maybe": 2, "Skip": 1}
        return (priority.get(j.recommended_action, 0), j.fit_score)
        
    scored_jobs.sort(key=sort_key, reverse=True)

    # 7. Save to Sinks
    if config.sinks.google_sheet.enabled:
        rprint("[blue]Saving to Google Sheet...[/blue]")
        gs = config.sinks.google_sheet
        gsheet_sink.save_to_gsheet(scored_jobs, gs.credentials_file, gs.sheet_id, gs.sheet_name)

    if config.sinks.sqlite:
        sqlite_sink.save_jobs(scored_jobs)

    # 8. Digest Summary
    print_digest(scored_jobs)

def print_digest(jobs):
    table = Table(title="Job Search Digest (Top 10)")
    table.add_column("Score", justify="right", style="cyan")
    table.add_column("Action", style="magenta")
    table.add_column("Title", style="white")
    table.add_column("Company", style="green")
    table.add_column("Location", style="yellow")
    table.add_column("Reason", style="dim")

    for job in jobs[:10]:
        table.add_row(
            f"{job.fit_score:.0f}",
            job.recommended_action,
            job.title[:30],
            job.company[:20],
            job.normalized_location[:20],
            job.fit_reasons[0] if job.fit_reasons else ""
        )
    
    console.print(table)
    
    # Counts
    counts = {"Apply": 0, "Maybe": 0, "Skip": 0}
    for j in jobs:
        if j.recommended_action in counts:
            counts[j.recommended_action] += 1
            
    rprint(f"[bold]Summary:[/bold] Found {len(jobs)} new jobs. Breakdown: {counts}")
    rprint(f"[bold green]Done![/bold green]")

if __name__ == "__main__":
    # If run directly as a script, we might need to adjust sys.path for imports to work
    # But better to just suggest running via main.py or -m
    try:
        app()
    except SystemExit:
        pass
    except Exception as e:
        rprint(f"[bold red]Error: {e}[/bold red]")
