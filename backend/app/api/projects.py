from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.rbac import Role, get_role, require_permission
from app.models.schemas import ProjectCreate, ProjectResponse
from app.services.orchestrator import PlatformOrchestrator, ProjectIntent


router = APIRouter()
orchestrator = PlatformOrchestrator()


@router.post("", response_model=ProjectResponse)
def create_project(payload: ProjectCreate, role: Role = Depends(get_role)):
    require_permission("projects:create", role)
    plan = orchestrator.create_project_plan(
        ProjectIntent(
            name=payload.name,
            owner=payload.owner,
            environment=payload.environment,
            database=payload.database,
            domain=payload.domain,
        ),
        github_org=settings.github_org,
    )
    return plan


@router.get("")
def list_project_templates(role: Role = Depends(get_role)):
    require_permission("projects:create", role)
    return {
        "templates": [
            {
                "name": "api-service",
                "description": "Backend API with Postgres, Kubernetes deployment, HPA, and dashboards.",
            },
            {
                "name": "worker-service",
                "description": "Queue worker with autoscaling, logs, alerts, and cost estimate.",
            },
            {
                "name": "static-web",
                "description": "Frontend app with CDN, S3, GitHub Actions, and vulnerability scanning.",
            },
        ]
    }
