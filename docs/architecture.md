# Architecture

Automadev is split into six layers.

## Layers

- Portal: Next.js interface for developers and platform engineers
- API: FastAPI control plane
- Guardian: security scanner and approval-gated mitigation planner
- Delivery: GitHub Actions, Jenkins, Argo CD, Docker registry
- Runtime: Kubernetes workloads on EKS-style infrastructure
- Observability: Prometheus, Grafana, Loki, alert rules, cost estimates

## Request Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Portal
    participant API
    participant Guardian
    participant GitOps
    participant K8s as Kubernetes

    Dev->>Portal: Create deployment
    Portal->>API: POST /api/deployments
    API-->>Portal: Secure manifest preview
    Dev->>Portal: Run security scan
    Portal->>API: POST /api/security/scan
    API->>Guardian: Scan workspace
    Guardian-->>API: Findings and mitigation plans
    Dev->>API: APPROVE-MITIGATION plan_id
    API->>GitOps: Commit approved change
    GitOps->>K8s: Sync desired state
```
