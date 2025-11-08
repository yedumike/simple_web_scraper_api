# main.py
from fastapi import FastAPI, HTTPException, BackgroundTasks
from models import ScrapeJob, Session
from scrape import scrape_url
from datetime import datetime

app = FastAPI(title="Web Scraper API")

# Home
@app.get("/")
def home():
    return {"message": "Welcome to the Web Scraper API"}

# Create a scrape job
@app.post("/scrape")
def create_scrape_job(url: str, background_tasks: BackgroundTasks):
    session = Session()
    try:
        job = ScrapeJob(url=url)
        session.add(job)
        session.commit()

        background_tasks.add_task(scrape_url, job.id, job.url)

        session.refresh(job)
        return {
            "id": job.id,
            "url": job.url,
            "status": job.status,
            "result": job.result,
            "created_at": job.created_at.isoformat()
        }
    finally:
        session.close()

# List all jobs
@app.get("/jobs")
def list_jobs():
    session = Session()
    jobs = session.query(ScrapeJob).all()
    session.close()

    return [
        {
            "id": job.id,
            "url": job.url,
            "status": job.status,
            "result": job.result or "Pending scrape...",
            "created_at": job.created_at.isoformat(),
            "updated_at": job.updated_at.isoformat(),
            "completed_at": job.completed_at.isoformat() if job.completed_at else None
        }
        for job in jobs
    ]

# Get single job
@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    session = Session()
    job = session.get(ScrapeJob, job_id)
    session.close()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "id": job.id,
        "url": job.url,
        "status": job.status,
        "result": job.result,
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
        "completed_at": job.completed_at.isoformat() if job.completed_at else None
    }

# Rerun a scrape job
@app.post("/jobs/{job_id}/rerun")
def rerun_job(job_id: int, background_tasks: BackgroundTasks):
    session = Session()
    job = session.get(ScrapeJob, job_id)
    if not job:
        session.close()
        return {"error": "Job not found"}

    job.status = "pending"
    job.result = None
    job.completed_at = None
    session.commit()

    background_tasks.add_task(scrape_url, job.id, job.url)
    session.close()
    return {"message": f"Job {job_id} is rerunning", "job_id": job.id}

# Delete a specific job
@app.delete("/jobs/{job_id}")
def delete_job(job_id: int):
    session = Session()
    job = session.get(ScrapeJob, job_id)
    if not job:
        session.close()
        return {"error": "Job not found"}

    session.delete(job)
    session.commit()
    session.close()
    return {"message": f"Job {job_id} deleted successfully"}

# Clear all jobs
@app.delete("/jobs")
def clear_jobs():
    session = Session()
    session.query(ScrapeJob).delete()
    session.commit()
    session.close()
    return {"message": "All jobs cleared"}
