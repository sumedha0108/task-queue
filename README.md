# Distributed Task Queue

A distributed task queue system built from scratch in Python — similar in concept to Celery. Jobs submitted via a REST API are pushed to Redis and processed asynchronously by a concurrent worker pool, keeping the API non-blocking.

## Architecture
```
Client → FastAPI (REST API) → Redis (Message Broker) → Worker Pool (5 threads)
                                                              ↓
                                                    send_email / resize_image / generate_report
```

## Features

- **Async job processing** — API returns instantly, worker handles jobs in the background
- **Concurrent worker pool** — 5 threads process jobs simultaneously via ThreadPoolExecutor
- **Retry logic** — failed jobs are retried up to 3 times with exponential backoff (2s, 4s, 8s)
- **Dead letter handling** — jobs that exhaust all retries are marked as permanently failed
- **Real task handlers** — email dispatch (Gmail SMTP), image resizing (Pillow), PDF generation (ReportLab)
- **Job status tracking** — real-time status updates across 4 states (pending → processing → completed → failed)
- **Containerized** — Redis broker runs via Docker Compose for consistent environments

## Tech Stack

- **Python** — core language
- **FastAPI** — REST API layer
- **Redis** — message broker and job status store
- **Docker Compose** — containerization
- **ThreadPoolExecutor** — concurrent worker pool
- **Pillow** — image processing
- **ReportLab** — PDF generation

## Getting Started

### Prerequisites
- Python 3.10+
- Docker Desktop

### Installation

1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/task-queue.git
cd task-queue
```

2. Create and activate virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root
```
GMAIL_ADDRESS=yourgmail@gmail.com
GMAIL_APP_PASSWORD=your_app_password
```

5. Start Redis
```bash
docker compose up -d
```

### Running the System

You need 2 terminals running simultaneously.

**Terminal 1 — Start the worker:**
```bash
python worker/worker.py
```

**Terminal 2 — Start the API:**
```bash
uvicorn api.main:app --reload
```

Visit **http://localhost:8000/docs** to access the interactive API UI.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/enqueue` | Submit a new job |
| GET | `/status/{job_id}` | Check job status |
| GET | `/health` | Check API and Redis health |

## Example Usage

**Submit an email job:**
```json
POST /enqueue
{
  "task": "send_email",
  "payload": {
    "to": "user@gmail.com",
    "subject": "Hello!",
    "body": "Sent from the task queue."
  }
}
```

**Submit an image resize job:**
```json
POST /enqueue
{
  "task": "resize_image",
  "payload": {
    "input_path": "test_assets/test.jpg",
    "width": 300,
    "height": 300
  }
}
```

**Submit a PDF generation job:**
```json
POST /enqueue
{
  "task": "generate_report",
  "payload": {
    "title": "Q1 Report",
    "filename": "q1_report.pdf",
    "content": ["Revenue: $142,000", "Users: 1,200", "Growth: 18%"]
  }
}
```

**Check job status:**
```json
GET /status/{job_id}

{
  "id": "abc123",
  "task": "send_email",
  "status": "completed",
  "retries": 0,
  "max_retries": 3
}
```

## Running the Test Suite
```bash
python test.py
```

Submits 5 concurrent jobs and tracks their status in real time.