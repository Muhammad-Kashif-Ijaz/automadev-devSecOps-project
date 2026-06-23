from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.rbac import Role, get_role, require_permission


router = APIRouter()


@router.get("/summary")
def observability_summary(role: Role = Depends(get_role)):
    require_permission("observability:read", role)
    return {
        "prometheus": settings.prometheus_url,
        "grafana": settings.grafana_url,
        "loki": settings.loki_url,
        "signals": [
            {"name": "Cluster CPU", "value": "42%", "status": "healthy"},
            {"name": "Cluster Memory", "value": "58%", "status": "healthy"},
            {"name": "Pod Restarts", "value": "0 critical", "status": "healthy"},
            {"name": "Open Alerts", "value": "1 warning", "status": "watch"},
        ],
        "dashboards": [
            "Platform Overview",
            "Project Cost and Capacity",
            "Deployment Health",
            "Security Guardian Findings",
        ],
    }
