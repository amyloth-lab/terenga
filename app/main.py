import os
from fastapi import FastAPI

app = FastAPI(title="Terenga Service", version=os.getenv("APP_VERSION", "0.1.0-dev"))

@app.get("/")
def root():
    return {
        "service": "terenga",
        "environment": os.getenv("APP_ENV", "dev"),
        "version": os.getenv("APP_VERSION", "0.1.0-dev"),
        "git_sha": os.getenv("GIT_SHA", "local"),
    }

@app.get("/healthz")
def healthz():
    return {"status": "alive"}

@app.get("/readyz")
def readyz():
    return {"status": "ready"}
