from __future__ import annotations
import redis
import json
from core.job import Job

# Connect to Redis running on your Mac via Docker
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

QUEUE_NAME = "job_queue"      # the name of our list in Redis
JOB_STATUS_PREFIX = "job:"    # we'll store job status as "job:<id>" in Redis


def push_job(job: Job) -> str:
    """
    Converts a Job object to JSON and pushes it into the Redis queue.
    Also saves the job's status separately so we can look it up anytime.
    Returns the job ID.
    """
    # Convert Job object → dictionary → JSON string
    job_data = json.dumps({
        "id": job.id,
        "task": job.task,
        "payload": job.payload,
        "status": job.status,
        "retries": job.retries,
        "max_retries": job.max_retries
    })

    # Push the JSON string to the LEFT side of the Redis list
    r.lpush(QUEUE_NAME, job_data)

    # Also store the job separately so we can check its status anytime
    # This is like a tracking system - separate from the queue itself
    r.set(f"{JOB_STATUS_PREFIX}{job.id}", job_data)

    print(f"[QUEUE] Job pushed: {job.id} | Task: {job.task}")
    return job.id


def pop_job() -> Job | None:
    """
    Pops a job from the RIGHT side of the Redis list (blocking).
    Waits up to 5 seconds for a job to appear if queue is empty.
    Returns a Job object or None if nothing came in 5 seconds.
    """
    # brpop = "blocking right pop" — waits for a job instead of returning immediately
    result = r.brpop(QUEUE_NAME, timeout=5)

    if result is None:
        return None   # no job arrived in 5 seconds, that's okay

    # result is a tuple: ("job_queue", "the json string")
    # we only want the second part — the actual job data
    _, job_data = result

    # Convert JSON string → dictionary → Job object
    data = json.loads(job_data)
    return Job(
        id=data["id"],
        task=data["task"],
        payload=data["payload"],
        status=data["status"],
        retries=data["retries"],
        max_retries=data["max_retries"]
    )


def update_job_status(job_id: str, status: str, retries: int = None):
    """
    Updates a job's status in Redis so we can track it via the API.
    Called by the worker when a job starts, completes, or fails.
    """
    # First get the current job data
    job_data = r.get(f"{JOB_STATUS_PREFIX}{job_id}")

    if job_data is None:
        return

    data = json.loads(job_data)
    data["status"] = status           # update the status

    if retries is not None:
        data["retries"] = retries     # update retry count if provided

    # Save it back to Redis
    r.set(f"{JOB_STATUS_PREFIX}{job_id}", json.dumps(data))
    print(f"[QUEUE] Job {job_id} status updated → {status}")


def get_job_status(job_id: str) -> dict | None:
    """
    Looks up a job by ID and returns its current data.
    Used by the API when someone calls GET /status/<job_id>
    """
    job_data = r.get(f"{JOB_STATUS_PREFIX}{job_id}")

    if job_data is None:
        return None

    return json.loads(job_data)