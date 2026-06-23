# One-Button Automation

Automadev is designed to start with one action.

## Windows

Double-click:

```text
START-AUTOMADEV.bat
```

The launcher runs `scripts/automadev-up.ps1`.

## Linux and macOS

```bash
./scripts/automadev-up.sh
```

## What The Launcher Does

1. Checks Docker is installed.
2. Checks Docker is running.
3. Creates `.env` from `.env.example` if needed.
4. Builds the backend and frontend images.
5. Starts Postgres, backend, frontend, Prometheus, Grafana, and Loki.
6. Waits for all major endpoints.
7. Writes `generated/setup/status.json`.
8. Opens the Automadev portal when launched from Windows.

## Readiness Score

The launcher checks:

- Developer Portal
- Automadev API
- Prometheus
- Grafana
- Loki

The goal for local demo is 100% readiness. For cloud deployment, the Kubernetes and GitOps assets model higher availability through replicas, autoscaling, disruption budgets, rollout controls, and alerts.
