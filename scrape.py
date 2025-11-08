# scrape.py
import requests
from bs4 import BeautifulSoup
from models import ScrapeJob, Session
from datetime import datetime

def scrape_url(job_id, url):
    """Fetch a webpage and update the database with the result."""
    session = Session()
    try:
        job = session.get(ScrapeJob, job_id)
        if not job:
            print(f"No job found with ID {job_id}")
            return

        # Mark job as in progress
        job.status = "in_progress"
        session.commit()

        # Fetch the webpage
        print(f"Scraping {url} ...")
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=10)

        # Parse result
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            title = soup.title.string.strip() if soup.title else "No title found"

            job.status = "complete"
            job.result = f"Title: {title}"
        else:
            job.status = "failed"
            job.result = f"Failed with status code {response.status_code}"

    except Exception as e:
        job.status = "failed"
        job.result = f"Error: {str(e)}"

    finally:
        if job:
            job.completed_at = datetime.now()  # set completed timestamp
        session.commit()
        session.close()
        print(f"Job {job_id} finished with status: {job.status if job else 'unknown'}")
