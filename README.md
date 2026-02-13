# Job Agent

A locally running, config-driven job searching agent.

## Structure

```
job-agent/
  job_agent/
    agent.py              # Main loop
    tools/                # Search, Fetch, Parse, Dedupe, Score
    sinks/                # SQLite, CSV, Notion
    config/               # Schema verification
  data/                   # Local database/CSVs
  config.yaml             # Your preferences
```

## Setup

1. Install dependencies:
   ```bash
   pip install -e .
   ```

2. Copy the example config and edit it:
   ```bash
   cp config.example.yaml config.yaml
   ```

## Usage

Run the agent with the default config:
```bash
python -m job_agent.agent run
```

Or use the installed command:
```bash
job-agent run
```

### Overrides

You can override specific settings via CLI flags for quick experiments:

```bash
# Search only in London
job-agent run --location "London, UK"

# Force remote only policies
job-agent run --remote-only

# Limit the number of jobs to fetch
job-agent run --limit 10
```

## Configuration

Edit `config.yaml` to customize:
*   **Keywords**: Titles you are looking for.
*   **Locations**: Where to look.
*   **Scoring**: Adjust weights for title match, seniority, etc.
*   **Sinks**: Enable/Disable SQLite, CSV, or Notion.
