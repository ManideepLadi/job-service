from .config import settings
from .models import CreateJobRequest, Job, JobStatus
from .store import JobStore
from .worker import worker

from fastapi import FastAPI, HTTPException

import asyncio
import logging
import uuid
import httpx

from contextlib import asynccontextmanager
from datetime import datetime,timezone



logging.basicConfig(level=settings.log_level)
logger  = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store = JobStore()
    app.state.queue = asyncio.Queue()
    app.state.client = httpx.AsyncClient()
    app.state.workers =  [
        asyncio.create_task(worker(f"w{i}", app.state.queue, app.state.store, app.state.client)
        )
        for i in range(settings.worker_count)
    ]
    logger.info("started %d workers", settings.worker_count)
    yield
    for t in app.state.workers:
        t.cancel()
    await app.state.client.aclose()
    logger.info("Shutdown complete")

app = FastAPI(title=settings.app_name, lifespan = lifespan)

@app.get("/healthz")
def healthz():
    return {"status":"ok","name":settings.app_name}

@app.post("/jobs", status_code = 202)
async def create_job(req:CreateJobRequest):
    job = Job(
        id = str(uuid.uuid4()),
        status = JobStatus.PENDING,
        payload = req.payload,
        created_at = datetime.now(timezone.utc),
    )
    await app.state.store.add(job)
    await app.state.queue.put(job)
    return {"id": job.id, "status":job.status}


@app.get("/jobs/{job_id}")
async def get_job(job_id:str):
    job =  await app.state.store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return job