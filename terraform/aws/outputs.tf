output "ecr_repositories" {
  description = "Automadev ECR repositories."
  value       = { for name, repo in aws_ecr_repository.images : name => repo.repository_url }
}

output "backup_bucket" {
  description = "S3 bucket for platform backups."
  value       = aws_s3_bucket.backups.bucket
}

output "github_actions_role_arn" {
  description = "Optional GitHub Actions role ARN."
  value       = try(aws_iam_role.github_actions[0].arn, null)
}
