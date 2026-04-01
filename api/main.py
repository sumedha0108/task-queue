from __future__ import annotations
import sys
import os

# Same as worker — tells Python where to find the core module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict

from core.job import Job
from core.queue import push_job, get_job_status

# Create the FastAPI app
# This is the main object that handles all incoming HTTP requests
app = FastAPI(
    title="Task Queue API",
    description="A distributed task queue built with Python, Redis and FastAPI",
    version="1.0.0"
)


# ─── Request Model ────────────────────────────────────────────────────────────

class EnqueueRequest(BaseModel):
    """
    Defines what the request body must look like when submitting a job.
    Pydantic automatically validates this — if someone sends wrong data,
    FastAPI returns a helpful error automatically.
    """
    task: str                  # e.g. "send_email"
    payload: Dict[str, Any]    # e.g. {"to": "user@gmail.com"}


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    """
    Health check endpoint.
    Lets you quickly confirm the API is running.
    """
    return {
        "message": "Task Queue API is running",
        "docs": "Visit /docs to test the API in your browser"
    }


@app.post("/enqueue")
def enqueue(request: EnqueueRequest):
    """
    Accepts a job request and pushes it into the Redis queue.

    Example request body:
    {
        "task": "send_email",
        "payload": {"to": "user@gmail.com", "subject": "Welcome!"}
    }

    Returns the job ID immediately — doesn't wait for the job to finish.
    This is the core concept of async job processing.
    """
    # Create a new Job object from the request
    job = Job(task=request.task, payload=request.payload)

    # Push it into Redis
    job_id = push_job(job)

    # Return immediately — the worker will handle it in the background
    return {
        "message": "Job enqueued successfully",
        "job_id": job_id,
        "task": request.task,
        "status": "pending"
    }


@app.get("/status/{job_id}")
def get_status(job_id: str):
    """
    Looks up a job by its ID and returns its current status.

    The {job_id} in the URL is a path parameter —
    e.g. GET /status/abc123 looks up job with ID abc123

    Possible statuses:
    - pending     → sitting in queue, not yet picked up
    - processing  → worker has picked it up and is running it
    - completed   → finished successfully
    - failed      → failed after all retries exhausted
    """
    job_data = get_job_status(job_id)

    # If no job found with that ID, return a 404 error
    if job_data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Job '{job_id}' not found"
        )

    return job_data


@app.get("/health")
def health():
    """
    Health check that also confirms Redis connection is working.
    Useful for monitoring in production systems.
    """
    try:
        from core.queue import r
        r.ping()   # Redis responds with PONG if it's alive
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Redis connection failed: {str(e)}"
        )
