variable "cluster_name" {
  description = "The name of the ECS cluster"
  type        = string
}

variable "service_name" {
  description = "The name of the ECS service"
  type        = string
}

variable "task_definition" {
  description = "The task definition for the ECS service"
  type        = string
}

variable "desired_count" {
  description = "The desired number of instances of the service"
  type        = number
  default     = 1
}

variable "container_port" {
  description = "The port on which the container listens"
  type        = number
}

variable "image" {
  description = "The Docker image to use for the container"
  type        = string
}

variable "cpu" {
  description = "The amount of CPU to allocate to the task"
  type        = string
  default     = "256"
}

variable "memory" {
  description = "The amount of memory to allocate to the task"
  type        = string
  default     = "512"
}

variable "vpc_id" {
  description = "The VPC ID where the ECS service will be deployed"
  type        = string
}

variable "subnet_ids" {
  description = "The subnet IDs where the ECS service will be deployed"
  type        = list(string)
}

variable "security_group_ids" {
  description = "The security group IDs to associate with the ECS service"
  type        = list(string)
}