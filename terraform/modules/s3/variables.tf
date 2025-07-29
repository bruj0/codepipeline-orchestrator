variable "bucket_name" {
  description = "The name of the S3 bucket to store artifacts"
  type        = string
}

variable "region" {
  description = "The AWS region where the S3 bucket will be created"
  type        = string
  default     = "us-east-1"
}

variable "versioning" {
  description = "Enable versioning for the S3 bucket"
  type        = bool
  default     = true
}

variable "lifecycle_rule" {
  description = "Lifecycle rules for the S3 bucket"
  type        = list(object({
    id      = string
    enabled = bool
    prefix  = string
    expiration {
      days = number
    }
  }))
  default = []
}