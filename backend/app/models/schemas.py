from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    owner: str = Field(min_length=2, max_length=80)
    environment: str = "dev"
    database: str = "postgres"
    domain: str | None = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    namespace: str
    repository: str
    status: str
    generated_tasks: list[str]


class DeploymentRequest(BaseModel):
    application_name: str = Field(min_length=2, max_length=63)
    docker_image: str
    cpu: str = "250m"
    memory: str = "256Mi"
    replicas: int = Field(default=2, ge=1, le=20)
    port: int = Field(default=8080, ge=1, le=65535)
    environment: str = "dev"


class DeploymentResponse(BaseModel):
    id: str
    status: str
    manifest: str
    next_steps: list[str]


class SecurityScanRequest(BaseModel):
    path: str = "."


class MitigationApproval(BaseModel):
    plan_id: str
    approval_command: str


class CostEstimateRequest(BaseModel):
    project_name: str
    replicas: int = Field(default=2, ge=1, le=100)
    cpu_millicores: int = Field(default=250, ge=50, le=8000)
    memory_mib: int = Field(default=256, ge=64, le=65536)
    storage_gib: int = Field(default=20, ge=0, le=5000)
    database_size: str = "small"
