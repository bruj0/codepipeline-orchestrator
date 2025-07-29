variable "pipeline_name" {
  description = "The name of the CodePipeline"
  type        = string
}

variable "s3_bucket" {
  description = "The S3 bucket to store artifacts"
  type        = string
}

variable "ecr_repository" {
  description = "The ECR repository for storing Docker images"
  type        = string
}

variable "codebuild_project_name" {
  description = "The name of the CodeBuild project"
  type        = string
}

variable "ecs_cluster_name" {
  description = "The name of the ECS cluster"
  type        = string
}

variable "ecs_service_name" {
  description = "The name of the ECS service"
  type        = string
}

variable "ecs_task_definition" {
  description = "The task definition for the ECS service"
  type        = string
}

variable "component_manifest" {
  description = "The component manifest in YAML format"
  type        = string
}