# Demo Guide

Use this flow when showing Automadev on GitHub, LinkedIn, or in an interview.

## 1. Start The Platform

Windows:

```text
START-AUTOMADEV.bat
```

Linux/macOS:

```bash
./scripts/automadev-up.sh
```

## 2. Open The Portal

```text
http://localhost:3000
```

Show:

- Autopilot launch status
- Project Factory
- Deployment Generator
- AI DevSecOps Guardian
- Mitigation Queue
- Cost and observability metrics

## 3. Show The API

```text
http://localhost:8000/docs
```

Useful endpoints:

- `/api/autopilot/bootstrap-plan`
- `/api/projects`
- `/api/deployments`
- `/api/security/scan`
- `/api/cost/estimate`

## 4. Show The DevOps Assets

- `.github/workflows/automadev-ci.yml`
- `kubernetes/base`
- `kubernetes/overlays/prod`
- `terraform/aws`
- `argocd/automadev-app.yaml`
- `monitoring/prometheus/alerts.yml`
- `security/opa-gatekeeper`

## 5. Explain The Safety Story

Automadev automatically detects risk and generates mitigations. It applies changes only after a positive approval command, which is safer than uncontrolled auto-fixing.
