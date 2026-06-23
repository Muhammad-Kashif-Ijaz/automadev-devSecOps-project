from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.rbac import Role, get_role, require_permission


router = APIRouter()


@router.get("/bootstrap-plan")
def bootstrap_plan(role: Role = Depends(get_role)):
    require_permission("observability:read", role)
    return {
        "mode": "one_button",
        "windows_launcher": "START-AUTOMADEV.bat",
        "linux_macos_command": "./scripts/automadev-up.sh",
        "make_target": "make launch",
        "steps": [
            "Verify Docker is installed and running",
            "Create .env from .env.example when missing",
            "Build and start all platform services",
            "Wait for portal, API, Prometheus, Grafana, and Loki",
            "Write generated/setup/status.json with readiness score",
            "Open the developer portal",
        ],
        "safety_model": {
            "live_actions_enabled": settings.enable_live_actions,
            "default_behavior": "generate plans and manifests, then require approval for live changes",
            "approval_command_format": "APPROVE-MITIGATION plan_id",
        },
    }


@router.get("/ha-target")
def ha_target(role: Role = Depends(get_role)):
    require_permission("observability:read", role)
    return {
        "target": "99.9999% design posture",
        "note": "No demo repository can guarantee real six-nines uptime by itself. Automadev models the controls needed for very high availability.",
        "controls": [
            "Multi-AZ Kubernetes node groups",
            "PodDisruptionBudgets",
            "HorizontalPodAutoscalers",
            "Readiness and liveness probes",
            "GitOps rollback workflow",
            "Prometheus alerts",
            "Security policy enforcement",
            "Approval-gated auto-remediation",
            "Backup and disaster recovery runbooks",
        ],
    }
