from .config import settings
from fastapi import FastAPI, HTTPException


app = FastAPI(title=settings.app_name)

@app.get("/healthz")
def healthz():
    return {"status":"ok","name":settings.app_name}