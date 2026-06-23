# Security Model

Automadev uses defense-in-depth patterns across the platform.

## Application Security

- FastAPI backend uses RBAC checks.
- Demo roles are provided with the `X-Automadev-Role` header.
- Live infrastructure actions are disabled by default.
- Mitigation actions require explicit approval.

## Container Security

- Runtime containers use non-root users.
- Kubernetes manifests drop Linux capabilities.
- Privilege escalation is disabled.
- Read-only root filesystems are configured in Kubernetes.

## Kubernetes Security

- Restricted pod security labels
- NetworkPolicies
- OPA Gatekeeper policies
- Resource requests and limits
- Readiness and liveness probes

## Supply Chain Security

- GitHub Actions token permissions are declared.
- Trivy config is included.
- ECR scan-on-push is enabled in Terraform.
- GitOps keeps deployment state reviewable.

## Production Hardening To Add

- Real SSO with OIDC
- Secrets Manager or External Secrets Operator
- Signed images with Cosign
- SBOM generation
- Runtime threat detection
- Centralized audit logging
