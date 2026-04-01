import uuid
import json
from dataclasses import dataclass, field
from typing import Any, Dict

@dataclass
class Job:
    task: str                     # name of the task e.g. "send_email"
    payload: Dict[str, Any]       # data the task needs e.g. {"to": "x@y.com"}
    id: str = field(default_factory=lambda: str(uuid.uuid4()))  # unique ID
    status: str = "pending"       # pending → processing → completed / failed
    retries: int = 0              # how many times this job has been retried
    max_retries: int = 3          # maximum retries before marking as failed