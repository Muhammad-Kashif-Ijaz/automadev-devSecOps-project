from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import settings
from app.core.rbac import Role, get_role, require_permission
from app.models.schemas import MitigationApproval, SecurityScanRequest
from app.services.security_scanner import AutomadevGuardian, findings_to_dict, plans_to_dict


router = APIRouter()
guardian = AutomadevGuardian()


@router.post("/scan")
def scan(payload: SecurityScanRequest, role: Role = Depends(get_role)):
    require_permission("security:scan", role)
    workspace = _resolve_workspace(payload.path)
    findings = guardian.scan_workspace(workspace)
    plans = guardian.create_plans(findings)
    return {
        "workspace": str(workspace),
        "finding_count": len(findings),
        "findings": findings_to_dict(findings),
        "mitigation_plans": plans_to_dict(plans),
        "approval_required": True,
    }


@router.post("/mitigate")
def mitigate(payload: MitigationApproval, role: Role = Depends(get_role)):
    require_permission("security:approve", role)
    workspace = _resolve_workspace(".")
    findings = guardian.scan_workspace(workspace)
    plans = {plan.id: plan for plan in guardian.create_plans(findings)}
    plan = plans.get(payload.plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Mitigation plan not found. Run a fresh scan first.")
    return guardian.apply_plan(workspace, plan, payload.approval_command)


def _resolve_workspace(path: str) -> Path:
    root = Path(settings.workspace).resolve()
    requested = (root / path).resolve()
    if not str(requested).startswith(str(root)):
        raise HTTPException(status_code=400, detail="Path is outside the configured workspace.")
    return requested
