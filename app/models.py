from enum import Enum
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

class JobStatus(str,Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

class CreateJobRequest(BaseModel):
    payload: str = Field(...,min_length = 1, max_length = 1000)

class Job(BaseModel):
    id: str
    status: JobStatus
    payload: str
    result: Optional[str] = None # filled when done
    error: Optional[str] = None # filled when failed
    created_at: datetime
