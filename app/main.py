import os
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Terenga Service", version=os.getenv("APP_VERSION", "0.1.0"))

Instrumentator(
    should_group_status_codes=False,
    excluded_handlers=["/healthz", "/readyz", "/metrics"],
).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)

@app.get("/")
def root():
    return {
        "service": "terenga",
        "environment": os.getenv("APP_ENV", "local"),
        "version": os.getenv("APP_VERSION", "0.1.0"),
        "git_sha": os.getenv("GIT_SHA", "dev"),
    }

@app.get("/healthz")
def healthz():
    return {"status": "alive"}

@app.get("/readyz")
def readyz():
    return {"status": "ready"}
