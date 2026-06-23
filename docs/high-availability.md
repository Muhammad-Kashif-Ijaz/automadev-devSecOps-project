# High Availability Design

Automadev uses a high-availability design posture for the platform layer.

## Important Note

No repository can honestly guarantee `99.9999%` uptime by itself. Real uptime depends on cloud architecture, operations, incident response, SLOs, budgets, traffic patterns, people, and provider availability.

This project demonstrates the controls a DevOps or Cloud Engineer would use to move a system toward very high availability.

## Controls Included

- Three or more replicas for platform services in production overlays
- `maxUnavailable: 0` rolling updates
- PodDisruptionBudgets for API and portal pods
- HorizontalPodAutoscalers
- Readiness and liveness probes
- Topology spread constraints across zones
- Argo CD self-healing and retry configuration
- Prometheus alerts for availability budget burn
- Multi-AZ RDS setting in Terraform
- Immutable ECR image tags
- Backup bucket with versioning and encryption

## Recovery Pattern

```mermaid
flowchart LR
    alert["Prometheus alert"] --> guardian["Automadev Guardian"]
    guardian --> plan["Mitigation plan"]
    plan --> approval["Positive approval command"]
    approval --> git["GitOps commit"]
    git --> argocd["Argo CD sync"]
    argocd --> verify["Health verification"]
```

## Practical SLO Example

- API availability target: 99.9% for local demo
- Production design target: 99.99%+
- Six-nines posture: requires multi-region failover, active monitoring, tested disaster recovery, and mature operations

Automadev includes the scaffolding and docs to discuss those tradeoffs during interviews.
