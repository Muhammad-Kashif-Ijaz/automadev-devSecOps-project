from fastapi import APIRouter, Depends

from app.core.rbac import Role, get_role, require_permission
from app.models.schemas import DeploymentRequest, DeploymentResponse
from app.services.deployment_generator import DeploymentSpec
from app.services.orchestrator import PlatformOrchestrator


router = APIRouter()
orchestrator = PlatformOrchestrator()


@router.post("", response_model=DeploymentResponse)
def create_deployment(payload: DeploymentRequest, role: Role = Depends(get_role)):
    require_permission("deployments:create", role)
    return orchestrator.create_deployment_plan(
        DeploymentSpec(
            application_name=payload.application_name,
            docker_image=payload.docker_image,
            cpu=payload.cpu,
            memory=payload.memory,
            replicas=payload.replicas,
            port=payload.port,
            environment=payload.environment,
        )
    )
