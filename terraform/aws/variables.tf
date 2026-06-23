variable "aws_region" {
  description = "AWS region."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name prefix."
  type        = string
  default     = "automadev"
}

variable "environment" {
  description = "Environment name."
  type        = string
  default     = "prod"
}

variable "github_owner" {
  description = "GitHub owner for OIDC trust policy."
  type        = string
}

variable "github_repo" {
  description = "GitHub repository for OIDC trust policy."
  type        = string
}

variable "github_oidc_provider_arn" {
  description = "Existing GitHub OIDC provider ARN. Leave empty to skip role creation."
  type        = string
  default     = ""
}

variable "allowed_admin_cidrs" {
  description = "CIDR ranges allowed to reach admin endpoints."
  type        = list(string)
  default     = []
}

variable "vpc_id" {
  description = "VPC ID for database security group."
  type        = string
}

variable "private_subnet_ids" {
  description = "Private subnet IDs across at least two availability zones."
  type        = list(string)
}

variable "database_password" {
  description = "Initial database password. Use Secrets Manager or a secure CI secret in real deployments."
  type        = string
  sensitive   = true
}
