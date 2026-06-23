# Operations Runbook

## Local Startup Failure

1. Start Docker Desktop.
2. Run `scripts/healthcheck.ps1` on Windows or `scripts/healthcheck.sh` on Linux/macOS.
3. Run `docker compose ps`.
4. Run `docker compose logs backend`.

## API Is Down

```bash
kubectl get pods -n automadev-prod
kubectl describe deployment automadev-api -n automadev-prod
kubectl logs deployment/automadev-api -n automadev-prod --tail=100
```

## Rollback

```bash
kubectl rollout undo deployment/automadev-api -n automadev-prod
kubectl rollout status deployment/automadev-api -n automadev-prod
```

## Security Finding

1. Run the Guardian scan.
2. Review severity and patch preview.
3. Approve with the exact `APPROVE-MITIGATION plan_id` command.
4. Commit generated changes through GitOps.
5. Verify Argo CD sync and health checks.
