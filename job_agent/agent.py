import typer
import yaml
import os
from typing import List, Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from .config.schema import AppConfig, SearchConfig
from .tools.web_search import plan_queries
from .tools.fetch import fetch_results
from .tools.parse import parse_html
from .tools.dedupe import deduplicate
from .tools.score import score_job
from .sinks import sqlite_sink, csv_sink, notion_sink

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
    config_file: str = typer.Option("config.yaml", "--config", "-c", help="Path to config file"),
    location: Optional[str] = typer.Option(None, help="Override location (replaces config)"),
    remote_only: bool = typer.Option(False, help="Force remote-only policy"),
    limit: Optional[int] = typer.Option(None, help="Override max jobs total"),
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

    # 3. Initialize Sinks/DB
    if config.sinks.sqlite:
        sqlite_sink.initialize_db()
        seen_ids = sqlite_sink.get_seen_ids()
    else:
        seen_ids = set()

    # 4. Plan Queries
    queries = plan_queries(config.search)
    rprint(f"Planned {len(queries)} queries: {queries}")

    all_jobs = []
    
    # 5. Main Loop (Fetch -> Parse)
    for query in queries:
        if len(all_jobs) >= config.run_limits.max_jobs_total:
            break
            
        rprint(f"Searching for: [bold]{query}[/bold]")
        
        # In a real app, iterate sources. specific sources handling simplified here.
        # We just query 'general' generic mock source
        raw_html = fetch_results(query)
        jobs = parse_html(raw_html, source="web")
        
        rprint(f"  Found {len(jobs)} raw results.")
        all_jobs.extend(jobs)
        
    # 6. Dedupe
    rprint(f"Deduping against {len(seen_ids)} existing records...")
    unique_jobs = deduplicate(all_jobs, seen_ids)
    rprint(f"  {len(unique_jobs)} new unique jobs found.")

    # 7. Score
    for job in unique_jobs:
        score_job(job, config.scoring, config.search)

    # Sort by score
    unique_jobs.sort(key=lambda x: x.score, reverse=True)

    # 8. Store
    if config.sinks.sqlite:
        sqlite_sink.save_jobs(unique_jobs)
        rprint(f"Saved to SQLite.")
        
    if config.sinks.csv:
        csv_sink.save_to_csv(unique_jobs)
        rprint(f"Saved to CSV.")

    if config.sinks.notion:
        notion_sink.save_to_notion(unique_jobs)

    # 9. Print Digest
    table = Table(title=f"Job Digest - Top Matches")
    table.add_column("Score", justify="right", style="cyan")
    table.add_column("Role", style="magenta")
    table.add_column("Company", style="green")
    table.add_column("Location")
    
    for job in unique_jobs[:10]: # Check top 10
        table.add_row(f"{job.score:.1f}", job.title, job.company, job.location)
        
    console.print(table)
    rprint(f"[bold green]Done![/bold green]")

if __name__ == "__main__":
    app()
