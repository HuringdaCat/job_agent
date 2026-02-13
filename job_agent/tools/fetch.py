import time
import random

def fetch_results(query: str, source: str = "general") -> str:
    """
    Simulates fetching search results from a job board or search engine.
    In a real app, this would use `requests` or `playwright`.
    """
    print(f"  [fetch] Fetching results for '{query}' from {source}...")
    time.sleep(0.5) # Be polite
    
    # Mock HTML response
    return f"""
    <html>
        <body>
            <div class="job-card" data-id="job-{random.randint(1000, 9999)}">
                <h2>{query.split(' in ')[0]} at TechCorp</h2>
                <span class="company">TechCorp</span>
                <span class="location">London, UK</span>
                <a href="https://example.com/job/123">Apply Now</a>
            </div>
            <div class="job-card" data-id="job-{random.randint(1000, 9999)}">
                <h2>Senior {query.split(' in ')[0]} at StartupInc</h2>
                <span class="company">StartupInc</span>
                <span class="location">Remote</span>
                 <a href="https://example.com/job/456">Apply Now</a>
            </div>
        </body>
    </html>
    """
