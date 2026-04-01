import requests
import time
import json

URL = "http://127.0.0.1:8000/enqueue"
STATUS_URL = "http://127.0.0.1:8000/status"

jobs = [
    {
        "task": "send_email",
        "payload": {
            "to": "test1@gmail.com",
            "subject": "Job 1 - Email Test",
            "body": "This is job 1 sent from test.py"
        }
    },
    {
        "task": "resize_image",
        "payload": {
            "input_path": "test_assets/test.jpg",
            "width": 100,
            "height": 100
        }
    },
    {
        "task": "generate_report",
        "payload": {
            "title": "Test Report",
            "filename": "test_report.pdf",
            "content": ["Revenue: $10,000", "Users: 500", "Growth: 20%"]
        }
    },
    {
        "task": "resize_image",
        "payload": {
            "input_path": "test_assets/test.jpg",
            "width": 200,
            "height": 200
        }
    },
    {
        "task": "fail_task",
        "payload": {
            "reason": "testing retry logic"
        }
    }
]

# ── Submit all 5 jobs ────────────────────────────────────────────
print("=" * 50)
print("Submitting 5 jobs simultaneously...")
print("=" * 50)

job_ids = []

for i, job in enumerate(jobs):
    response = requests.post(URL, json=job)
    data = response.json()
    job_ids.append(data["job_id"])
    print(f"[JOB {i+1}] Submitted → {data['task']} | ID: {data['job_id']}")

# ── Poll status every 2 seconds ──────────────────────────────────
print("\nTracking job statuses...\n")

# Keep polling until all jobs reach a terminal state
terminal_states = {"completed", "failed"}
max_attempts = 15  # stop after 30 seconds regardless

for attempt in range(max_attempts):
    time.sleep(2)
    print(f"--- Status check {attempt + 1} ---")

    all_done = True

    for i, job_id in enumerate(job_ids):
        response = requests.get(f"{STATUS_URL}/{job_id}")
        data = response.json()
        status = data["status"]
        task = data["task"]
        retries = data["retries"]

        # Add retry info if job has been retried
        retry_info = f" (retries: {retries})" if retries > 0 else ""
        print(f"[JOB {i+1}] {task:<20} → {status}{retry_info}")

        if status not in terminal_states:
            all_done = False

    print()

    if all_done:
        print("=" * 50)
        print("All jobs finished!")
        print("=" * 50)
        break