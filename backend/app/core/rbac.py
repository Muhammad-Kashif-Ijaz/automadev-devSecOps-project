from enum import Enum
from fastapi import Header, HTTPException, status


class Role(str, Enum):
    developer = "developer"
    team_lead = "team_lead"
    devops_admin = "devops_admin"


ROLE_PERMISSIONS = {
    Role.developer: {
        "projects:create",
        "deployments:create",
        "security:scan",
        "observability:read",
        "cost:read",
    },
    Role.team_lead: {
        "projects:create",
        "deployments:create",
        "deployments:approve",
        "security:scan",
        "security:approve",
        "observability:read",
        "cost:read",
    },
    Role.devops_admin: {
        "*",
    },
}


def get_role(x_automadev_role: str | None = Header(default="developer")) -> Role:
    try:
        return Role(x_automadev_role or "developer")
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Unknown Automadev role: {x_automadev_role}",
        ) from exc


def require_permission(permission: str, role: Role) -> None:
    permissions = ROLE_PERMISSIONS[role]
    if "*" in permissions or permission in permissions:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=f"Role '{role.value}' lacks permission '{permission}'",
    )
