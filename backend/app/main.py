from fastapi import FastAPI

from app.database import Base, engine
from app.routes import applications, deployments, environments, metrics, versions


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Edge Deployment Automation Platform",
    description="Deployment automation for edge-style applications with health checks, retries, rollback, logs, and metrics.",
    version="0.1.0",
)

app.include_router(applications.router)
app.include_router(versions.router)
app.include_router(environments.router)
app.include_router(deployments.router)
app.include_router(metrics.router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
