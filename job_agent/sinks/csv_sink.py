import csv
from typing import List
from ..models import JobPosting
import os

CSV_PATH = "data/jobs.csv"

def save_to_csv(jobs: List[JobPosting]):
    file_exists = os.path.isfile(CSV_PATH)
    
    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["id", "title", "company", "location", "score", "url"])
        
        for job in jobs:
            writer.writerow([job.id, job.title, job.company, job.location, job.score, job.url])
