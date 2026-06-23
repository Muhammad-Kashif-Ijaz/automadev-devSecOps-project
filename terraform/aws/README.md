# Automadev AWS Terraform

This folder is a production-style starter for deploying Automadev dependencies on AWS.

It models:

- EKS cluster across multiple availability zones
- Managed node groups
- ECR repositories
- RDS PostgreSQL
- S3 backup bucket
- IAM roles for GitHub Actions OIDC
- Route53 hosted zone records

The file is intentionally compact so the project remains reviewable on GitHub.

## Plan

```bash
terraform init
terraform plan \
  -var="github_owner=Muhammad-Kashif-Ijaz" \
  -var="github_repo=automadev-devSecOps-project" \
  -var="vpc_id=vpc-xxxxxxxx" \
  -var='private_subnet_ids=["subnet-aaa","subnet-bbb","subnet-ccc"]' \
  -var="database_password=replace-with-a-secret"
```
