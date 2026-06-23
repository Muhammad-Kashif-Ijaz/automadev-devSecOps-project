from fastapi import APIRouter, Depends

from app.core.rbac import Role, get_role, require_permission
from app.models.schemas import CostEstimateRequest
from app.services.cost_engine import CostInput, estimate_monthly_cost


router = APIRouter()


@router.post("/estimate")
def estimate(payload: CostEstimateRequest, role: Role = Depends(get_role)):
    require_permission("cost:read", role)
    return estimate_monthly_cost(
        CostInput(
            project_name=payload.project_name,
            replicas=payload.replicas,
            cpu_millicores=payload.cpu_millicores,
            memory_mib=payload.memory_mib,
            storage_gib=payload.storage_gib,
            database_size=payload.database_size,
        )
    )
