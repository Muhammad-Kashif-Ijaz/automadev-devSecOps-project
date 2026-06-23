# AI DevSecOps Guardian

Automadev Guardian is the security automation layer.

## What It Scans

- Dockerfiles
- Kubernetes YAML
- Terraform files
- GitHub Actions workflows

## Current Detection Examples

- Docker images using `latest`
- Dockerfiles without a non-root user
- Kubernetes privileged containers
- Kubernetes privilege escalation
- Kubernetes workloads missing resource limits
- Terraform public S3 ACLs
- Terraform sensitive ports open to the internet
- Terraform wildcard IAM permissions
- GitHub Actions workflows missing token permissions

## Mitigation Model

The Guardian does not blindly change production systems.

It follows this pattern:

```text
scan -> explain risk -> generate mitigation plan -> wait for approval -> apply safe patch -> audit
```

Approval command format:

```text
APPROVE-MITIGATION plan_id
```

## Why Approval Matters

Automatic mitigation can be dangerous when the system does not know business intent. For example, closing a port, changing an IAM policy, or replacing an image tag could break production. Automadev uses a safer design: automatic detection and planning, with human approval before changes.

That is the right DevSecOps story for a real engineering team.
