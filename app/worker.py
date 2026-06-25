import asyncio
import logging

import httpx

from .config import settings
from .models import Job, JobStatus
from .store import JobStore

logger = logging.getLogger(__name__)


async def process_job(job: Job, store:JobStore, client:httpx.AsyncClient) -> None:
    job.status = JobStatus.PROCESSING
    await store.update(job)

    for attempt in range(1,settings.max_retries+1):
        try:
            resp = await client.post(
                settings.upstream_url,
                json = {"payload":job.payload},
                timeout = settings.upstream_timeout_seconds,
                )
            resp.raise_for_status()
            job.status = JobStatus.DONE
            job.result = f"processed {len(job.payload)} chars"
            await store.update(job)
            logger.info("job %s done on attempt %d", job.id, attempt)
            return
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            logger.warning("job %s done on attempt %d", job.id, attempt)
            await asyncio.sleep(2**(attempt-1)) #1s, 2s, 4s backoff
        
    job.status =  JobStatus.FAILED
    job.error = "upstream failed after retries"
    await store.update(job)
    logger.error("job %s failed permanently", job.id)


async def worker(name: str, queue: asyncio.Queue, store: JobStore, client: httpx.AsyncClient)-> None:
    logger.info("worker %s started", name)
    while True:
        job = await queue.get()
        try: 
            await process_job(job,store, client)
        except Exception:
            logger.exception("worker %s crashed on job %s",name, job.id)
        finally:
            queue.task_done()
