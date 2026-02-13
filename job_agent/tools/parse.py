from bs4 import BeautifulSoup
from typing import List
from ..models import JobPosting
import hashlib

def parse_html(html_content: str, source: str) -> List[JobPosting]:
    """
    Parses raw HTML into JobPosting objects.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    jobs = []
    
    for card in soup.find_all(class_="job-card"):
        title = card.find('h2').text.strip()
        company = card.find(class_='company').text.strip()
        location = card.find(class_='location').text.strip()
        link = card.find('a')['href']
        
        # improved unique ID generation
        unique_string = f"{source}-{title}-{company}"
        job_id = hashlib.md5(unique_string.encode()).hexdigest()

        job = JobPosting(
            id=job_id,
            title=title,
            company=company,
            location=location,
            url=link,
            source=source,
            description="Parsed from HTML"
        )
        jobs.append(job)
        
    return jobs
