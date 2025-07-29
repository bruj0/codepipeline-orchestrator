// filepath: /infra-cloud-bp/infra-cloud-bp/terraform/modules/ecr/variables.tf
variable "ecr_repository_name" {
  description = "The name of the ECR repository"
  type        = string
}

variable "ecr_image_tag" {
  description = "The tag for the Docker image"
  type        = string
  default     = "latest"
}

variable "ecr_lifecycle_policy" {
  description = "The lifecycle policy for the ECR repository"
  type        = string
  default     = jsonencode({
    rules = [
      {
        rulePriority = 1
        selection    = {
          tagStatus = "tagged"
          tagPrefixList = ["prod-"]
        }
        action = {
          type = "expire"
        }
        expiration = {
          days = 30
        }
      }
    ]
  })
}