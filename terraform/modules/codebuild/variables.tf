variable "codebuild_project_name" {
  description = "The name of the CodeBuild project"
  type        = string
}

variable "codebuild_source" {
  description = "The source location for the CodeBuild project"
  type        = string
}

variable "codebuild_environment_image" {
  description = "The Docker image to use for the CodeBuild environment"
  type        = string
}

variable "codebuild_environment_type" {
  description = "The type of environment for the CodeBuild project"
  type        = string
  default     = "LINUX_CONTAINER"
}

variable "codebuild_service_role" {
  description = "The ARN of the IAM role that CodeBuild will use"
  type        = string
}

variable "codebuild_timeout" {
  description = "The timeout in minutes for the CodeBuild project"
  type        = number
  default     = 60
}

variable "codebuild_artifacts_type" {
  description = "The type of artifacts produced by the CodeBuild project"
  type        = string
  default     = "NO_ARTIFACTS"
}

variable "codebuild_environment_variables" {
  description = "Environment variables to pass to the CodeBuild project"
  type        = map(string)
  default     = {}
}