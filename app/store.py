import asyncio
from typing import Optional

from .models import Job

class JobStore:
    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._lock = asyncio.Lock()

    async def add(self, job:Job) -> None:
        async with self._lock:
            self._jobs[job.id]=job

    async def get(self,job_id:str) -> Optional[Job]:
        async with self._lock:
            return self._jobs.get(job_id)
        
    async def update(self, job:Job) -> None:
        async with self._lock:
            self._jobs[job.id] = job

    async def count(self) -> int:
        async with self._lock:
            return len(self._jobs)