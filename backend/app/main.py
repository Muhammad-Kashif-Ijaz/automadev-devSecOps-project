from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import autopilot, cost, deployments, observability, projects, security
from app.core.config import settings


app = FastAPI(
    title="Automadev API",
    description="Self-service developer platform with approval-gated DevSecOps automation.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(deployments.router, prefix="/api/deployments", tags=["deployments"])
app.include_router(security.router, prefix="/api/security", tags=["security"])
app.include_router(observability.router, prefix="/api/observability", tags=["observability"])
app.include_router(cost.router, prefix="/api/cost", tags=["cost"])
app.include_router(autopilot.router, prefix="/api/autopilot", tags=["autopilot"])


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "automadev-api"}


@app.get("/readyz")
def readyz():
    return {
        "status": "ready",
        "live_actions_enabled": settings.enable_live_actions,
        "workspace": settings.workspace,
    }
