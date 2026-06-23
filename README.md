# Automadev

Automadev is a self-service DevSecOps platform project that demonstrates how a modern internal developer platform can automate environment creation, Kubernetes deployments, monitoring, cost estimation, and approval-gated security remediation.

Repository name:

```text
automadev-devSecOps-project
```

GitHub repository:

```text
https://github.com/Muhammad-Kashif-Ijaz/automadev-devSecOps-project
```

This is not a simple CI/CD demo. It is a full DevOps and cloud engineering project designed to show platform engineering thinking, secure automation, GitOps workflows, observability, infrastructure-as-code, and high-availability design.

## What Problem Automadev Solves

In many companies, developers wait for DevOps or platform engineers to:

- Create GitHub repositories
- Create Kubernetes namespaces
- Configure CI/CD pipelines
- Provision databases and storage
- Add monitoring dashboards
- Configure security policies
- Review vulnerabilities
- Deploy applications safely

Automadev turns those repeated tasks into self-service workflows. A developer or platform engineer can use one portal and one API to generate secure deployment manifests, estimate cost, scan for risks, and prepare GitOps-ready changes.

## Main Features

- One-button local setup for Windows, Linux, and macOS
- Developer portal built with Next.js
- FastAPI backend control plane
- Project factory for self-service environment planning
- Kubernetes deployment generator with secure defaults
- AI-style DevSecOps Guardian for security scanning and mitigation plans
- Approval-gated remediation using positive commands such as `APPROVE-MITIGATION plan_id`
- RBAC demo roles for Developer, Team Lead, and DevOps Admin
- GitHub Actions and Jenkins CI/CD examples
- Argo CD GitOps application manifest
- Kubernetes high-availability manifests
- Helm chart for platform deployment
- Terraform AWS starter for ECR, RDS, S3 backups, IAM, and OIDC patterns
- Prometheus, Grafana, Loki, and alert rules
- OPA Gatekeeper security policy examples
- Trivy configuration for vulnerability and misconfiguration scanning

## Architecture

```mermaid
flowchart TB
    portal["Developer Portal\nNext.js"]
    api["Automadev API\nFastAPI"]
    guardian["DevSecOps Guardian\nScan, plan, approve, mitigate"]
    git["GitHub Actions"]
    jenkins["Jenkins"]
    registry["Container Registry\nGHCR or ECR"]
    argocd["Argo CD\nGitOps Sync"]
    k8s["Kubernetes / EKS"]
    terraform["Terraform AWS"]
    observability["Prometheus + Grafana + Loki"]
    cost["Cost Estimation"]

    portal --> api
    api --> guardian
    api --> terraform
    api --> git
    api --> jenkins
    git --> registry
    registry --> argocd
    argocd --> k8s
    terraform --> k8s
    k8s --> observability
    api --> cost
```

## Repository Structure

```text
automadev-devSecOps-project/
├── frontend/                 # Next.js developer portal
├── backend/                  # FastAPI API and DevSecOps Guardian
├── terraform/                # AWS infrastructure starter
├── kubernetes/               # Kustomize manifests
├── helm-charts/              # Helm chart for Automadev
├── github-actions/           # Reusable workflow example
├── jenkins/                  # Jenkinsfile pipeline
├── argocd/                   # Argo CD GitOps application
├── monitoring/               # Prometheus, Grafana, Loki
├── security/                 # Trivy and OPA Gatekeeper policies
├── docs/                     # Detailed documentation and runbooks
├── diagrams/                 # Mermaid architecture diagram
├── scripts/                  # One-button setup and health checks
├── START-AUTOMADEV.bat       # Windows one-button launcher
├── STOP-AUTOMADEV.bat        # Windows stop script
├── docker-compose.yml        # Local platform stack
└── README.md
```

## Prerequisites

For local demo:

- Docker Desktop or Docker Engine
- Docker Compose
- Git

Optional for cloud and Kubernetes work:

- kubectl
- Terraform
- Helm
- AWS CLI
- Argo CD CLI

## One-Button Setup

### Windows

From the project folder, double-click:

```text
START-AUTOMADEV.bat
```

This starts the full local platform and opens the portal.

### Linux and macOS

From the project folder:

```bash
chmod +x scripts/automadev-up.sh scripts/healthcheck.sh
./scripts/automadev-up.sh
```

### Make Command

```bash
make launch
```

## What The One-Button Setup Does

The setup script automatically:

1. Checks Docker is installed.
2. Checks Docker is running.
3. Creates `.env` from `.env.example` if it does not exist.
4. Builds backend and frontend containers.
5. Starts Postgres, backend, frontend, Prometheus, Grafana, and Loki.
6. Waits for each service to become ready.
7. Writes a readiness report to `generated/setup/status.json`.
8. Shows the local URLs.

## Local URLs

After startup, open:

```text
Developer Portal: http://localhost:3000
API Docs:         http://localhost:8000/docs
Grafana:          http://localhost:3001
Prometheus:       http://localhost:9090
Loki:             http://localhost:3100
```

## Manual Docker Compose Setup

If you prefer manual commands:

```bash
cp .env.example .env
docker compose up --build
```

To stop:

```bash
docker compose down
```

## Backend Only

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:

```text
http://localhost:8000/docs
```

## Frontend Only

```bash
cd frontend
npm install
npm run dev
```

Then open:

```text
http://localhost:3000
```

## Demo Flow

Use this sequence when showing the project to a recruiter or interviewer:

1. Start the platform with `START-AUTOMADEV.bat` or `./scripts/automadev-up.sh`.
2. Open the portal at `http://localhost:3000`.
3. Click or show the Autopilot panel.
4. Generate a sample project from the Project Factory.
5. Generate a Kubernetes deployment manifest.
6. Run the DevSecOps Guardian scan.
7. Show the mitigation queue and approval command format.
8. Open Grafana and Prometheus.
9. Show the Kubernetes, Terraform, GitHub Actions, Jenkins, Argo CD, and security folders.

## API Demo Endpoints

The backend exposes these important endpoints:

```text
GET  /healthz
GET  /readyz
GET  /api/autopilot/bootstrap-plan
GET  /api/autopilot/ha-target
POST /api/projects
POST /api/deployments
POST /api/security/scan
POST /api/security/mitigate
GET  /api/observability/summary
POST /api/cost/estimate
```

Demo RBAC uses this request header:

```text
X-Automadev-Role: developer
X-Automadev-Role: team_lead
X-Automadev-Role: devops_admin
```

## DevSecOps Guardian Workflow

Automadev does not blindly change infrastructure. It follows a safer approval-gated workflow:

```text
Scan repository
      ↓
Detect risky patterns
      ↓
Generate mitigation plan
      ↓
Wait for positive approval command
      ↓
Apply allowlisted defensive fix
      ↓
Write audit record
```

Example approval command:

```text
APPROVE-MITIGATION plan_123abc
```

The Guardian scans for examples such as:

- Dockerfiles without non-root users
- Floating `latest` image tags
- Kubernetes privileged containers
- Kubernetes privilege escalation
- Missing Kubernetes resource controls
- Terraform public S3 ACLs
- Sensitive ports open to the internet
- Wildcard IAM permissions
- GitHub Actions workflows without token permissions

## Run Security Scan Locally

```bash
cd backend
python -m app.services.guardian_cli --workspace ..
```

The clean project baseline should return:

```text
finding_count: 0
```

## Deployment Generator

The deployment generator creates Kubernetes manifests with:

- Namespace
- Deployment
- Service
- HorizontalPodAutoscaler
- Readiness probe
- Liveness probe
- Non-root security context
- Dropped Linux capabilities
- Resource requests and limits

This is useful because it shows how the platform can generate secure-by-default application deployments.

## GitOps Deployment Flow

```text
Developer pushes code
      ↓
GitHub Actions builds and scans image
      ↓
Image is pushed to GHCR or ECR
      ↓
Manifest is committed to GitOps repo
      ↓
Argo CD syncs desired state
      ↓
Kubernetes deploys workload
      ↓
Prometheus and Grafana monitor health
```

The Argo CD app is here:

```text
argocd/automadev-app.yaml
```

## Kubernetes Deployment

Render or apply the production overlay:

```bash
kubectl kustomize kubernetes/overlays/prod
kubectl apply -k kubernetes/overlays/prod
```

The Kubernetes manifests include:

- Multi-replica deployments
- Rolling updates with `maxUnavailable: 0`
- PodDisruptionBudgets
- HorizontalPodAutoscalers
- NetworkPolicies
- Ingress
- Secure pod and container contexts
- Restricted pod security labels

## Helm Deployment

The Helm chart is here:

```text
helm-charts/automadev
```

Install example:

```bash
helm upgrade --install automadev ./helm-charts/automadev \
  --namespace automadev-prod \
  --create-namespace
```

## Terraform AWS Starter

The Terraform files are here:

```text
terraform/aws
```

Example plan:

```bash
cd terraform/aws
terraform init
terraform plan \
  -var="github_owner=Muhammad-Kashif-Ijaz" \
  -var="github_repo=automadev-devSecOps-project" \
  -var="vpc_id=vpc-xxxxxxxx" \
  -var='private_subnet_ids=["subnet-aaa","subnet-bbb","subnet-ccc"]' \
  -var="database_password=replace-with-a-secure-secret"
```

Terraform models:

- ECR repositories
- Encrypted S3 backup bucket
- RDS PostgreSQL
- Multi-AZ database setting
- GitHub Actions OIDC role pattern
- Secure infrastructure defaults

## Monitoring And Logging

The local stack includes:

- Prometheus for metrics
- Grafana for dashboards
- Loki for logs
- Alert rules for platform health

Important files:

```text
monitoring/prometheus/prometheus.yml
monitoring/prometheus/alerts.yml
monitoring/grafana/dashboards/platform-overview.json
monitoring/loki/local-config.yaml
```

## Security Controls

Automadev includes:

- RBAC demo roles
- Approval-gated mitigation
- Kubernetes NetworkPolicies
- OPA Gatekeeper policy examples
- Trivy scanning config
- Non-root containers
- Read-only root filesystems in Kubernetes
- Dropped Linux capabilities
- Secure GitHub Actions permissions
- ECR scan-on-push in Terraform

## High Availability Design

Automadev includes a **99.9999% design posture**, not a fake uptime guarantee. A GitHub demo repository cannot honestly guarantee six-nines uptime by itself.

The project demonstrates controls that support high availability:

- Multiple replicas
- Horizontal autoscaling
- PodDisruptionBudgets
- Multi-zone topology spread
- Health probes
- GitOps self-healing
- Alerting
- Rollback workflow
- Backup strategy
- Secure automation

See:

```text
docs/high-availability.md
```

## Useful Commands

Start full local stack:

```bash
./scripts/automadev-up.sh
```

Check health:

```bash
./scripts/healthcheck.sh
```

Run backend tests:

```bash
cd backend
python -m unittest discover -s tests -p "test_*.py"
```

Run Guardian scan:

```bash
cd backend
python -m app.services.guardian_cli --workspace ..
```

Render Kubernetes:

```bash
kubectl kustomize kubernetes/overlays/prod
```

Stop local stack:

```bash
docker compose down
```

## Troubleshooting

### Docker is not running

Start Docker Desktop or Docker Engine, then run the setup script again.

### Port already in use

Check if another app is using:

```text
3000, 3001, 8000, 9090, 3100, 5432
```

Stop the conflicting app or update `docker-compose.yml`.

### Frontend cannot reach API

Check:

```text
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then restart the frontend container.

### API is not ready

Check backend logs:

```bash
docker compose logs backend
```

### Kubernetes apply fails

Check your context:

```bash
kubectl config current-context
```

Then validate the manifests:

```bash
kubectl kustomize kubernetes/overlays/prod
```

## Project Value For Your GitHub

This project shows practical skills in:

- DevOps automation
- Platform engineering
- DevSecOps
- Docker
- Kubernetes
- Terraform
- GitHub Actions
- Jenkins
- Argo CD
- Monitoring and logging
- Secure infrastructure design
- Cost awareness
- High-availability planning

It is designed to look like something a junior DevOps or cloud engineer could build inside a real company as an internal developer platform prototype.

## Future Improvements

- Real GitHub API integration for repository creation
- Real Kubernetes API deployment mode
- AWS Cost Explorer integration
- Slack or email approval notifications
- Canary deployments
- Blue-green deployments
- Cosign image signing
- SBOM generation
- Secrets Manager integration
- OIDC/SSO login
