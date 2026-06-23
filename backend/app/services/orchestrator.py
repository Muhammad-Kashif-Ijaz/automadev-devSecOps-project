import hashlib
import time
from dataclasses import dataclass

from app.services.deployment_generator import DeploymentSpec, generate_kubernetes_manifest, normalize_name


@dataclass(frozen=True)
class ProjectIntent:
    name: str
    owner: str
    environment: str
    database: str = "postgres"
    domain: str | None = None


class PlatformOrchestrator:
    def create_project_plan(self, intent: ProjectIntent, github_org: str) -> dict:
        name = normalize_name(intent.name)
        env = normalize_name(intent.environment)
        project_id = "proj_" + hashlib.sha1(f"{name}:{intent.owner}:{time.time()}".encode("utf-8")).hexdigest()[:10]
        namespace = f"{name}-{env}"

        tasks = [
            f"Create GitHub repository {github_org}/{name}",
            f"Create Kubernetes namespace {namespace}",
            f"Generate CI/CD workflow for {name}",
            f"Provision {intent.database} database module",
            "Attach Prometheus service monitor and Grafana dashboard",
            "Create default RBAC bindings for developer and team lead roles",
        ]
        if intent.domain:
            tasks.append(f"Create DNS record {intent.domain}")

        return {
            "id": project_id,
            "name": name,
            "namespace": namespace,
            "repository": f"https://github.com/{github_org}/{name}",
            "status": "planned",
            "generated_tasks": tasks,
        }

    def create_deployment_plan(self, spec: DeploymentSpec) -> dict:
        deployment_id = "deploy_" + hashlib.sha1(f"{spec.application_name}:{time.time()}".encode("utf-8")).hexdigest()[:10]
        manifest = generate_kubernetes_manifest(spec)
        return {
            "id": deployment_id,
            "status": "generated",
            "manifest": manifest,
            "next_steps": [
                "Review the manifest preview.",
                "Commit the manifest to the GitOps repository.",
                "Let Argo CD sync the application to the target cluster.",
            ],
        }
