# Job Search Agent

A sophisticated, config-driven job search automation tool designed to find high-quality listings while prioritizing canonical sources and clean data.

## 🚀 Key Features

*   **Reliability First**: Prioritizes direct source / ATS links (Greenhouse, Lever, Ashby, Workday) over aggregators.
*   **Tiered Search Strategy**:
    *   **Tier 1**: Targeted ATS search for direct company listings.
    *   **Tier 2**: Aggregator search (LinkedIn, Indeed, Glassdoor) via `JobSpy` as a fallback.
*   **Smart Deduplication**: Uses content fingerprinting (`job_key`) and canonical URL resolution to prevent duplicates across runs.
*   **Custom Scoring**: Weighted scoring system for Title, Seniority, Remote status, and Company Allow/Blocklists.
*   **Google Sheets Sync**: Structured, normalized rows (Title, Company, Location, Fit Score, Action, Reasons) synced to your sheet.
*   **Config-Driven**: All preferences (keywords, locations, weights) defined in `config.yaml`.

## 📂 Project Structure

```
job-agent/
├── job_agent/
│   ├── agent.py            # Orchestrator & CLI entry point
│   ├── config/             # Configuration schemas
│   ├── tools/              # Core logic modules
│   │   ├── web_search.py   # Query planner (Tier 1 & 2)
│   │   ├── fetch.py        # Validated scrapers (JobSpy + DDG)
│   │   ├── parse.py        # Normalization & extraction
│   │   ├── dedupe.py       # Fingerprint & URL tracking
│   │   └── score.py        # Fit scoring engine
│   └── sinks/              # Data exporters
│       ├── gsheet_sink.py  # Google Sheets integration
│       └── sqlite_sink.py  # Local history database
├── data/                   # Local database (SQLite)
├── config.yaml             # User configuration
├── credentials.json        # Google Cloud credentials
└── main.py                 # Entry point
```

## 🛠️ Setup

### 1. Environment Support
It is recommended to use the provided Conda environment.

```bash
conda activate job-agent
pip install -r requirements.txt
```

### 2. Configuration (`config.yaml`)
Copy the example config and customize your search terms, locations, and scoring weights.

```yaml
search:
  keywords: ["Bioinformatics Scientist", "Computational Biologist"]
  locations: ["United States", "Remote"]
  remote_policy: "remote-allowed"

scoring:
  weights:
    title_match: 0.5
    seniority_match: 0.3
    remote_match: 0.2
```

### 3. Google Sheets Setup
1.  Create a Google Cloud Project and enable the **Google Sheets API** and **Google Drive API**.
2.  Create a Service Account and download the JSON key file as `credentials.json` in the project root.
3.  Share your target Google Sheet with the `client_email` found inside `credentials.json`.
4.  Add the Sheet ID to `config.yaml`.

## 🏃 Usage

**Basic Run**:
```bash
python main.py
```

**Common Options**:

Limit the number of jobs (good for testing):
```bash
python main.py --limit 10
```

Override location temporarily:
```bash
python main.py --location "Boston, MA"
```

Force remote-only search:
```bash
python main.py --remote-only
```

## 📊 Output

*   **Console**: Real-time search progress, hit counts, and a summary table of top candidates.
*   **Google Sheet**: Appends new unique rows with `Fit Score` and `Recommended Action` (Apply/Maybe/Skip).
*   **SQLite**: Locally caches all seen jobs to ensure robust deduplication across sessions.
