// filepath: /home/bruj0/projects/argo-cicd/infra-cloud-bp/terraform/modules/codebuild/main.tf
resource "aws_codebuild_project" "this" {
  name          = var.project_name
  description   = var.project_description
  build_timeout = var.build_timeout

  source {
    type            = "S3"
    location        = "${var.s3_bucket}/${var.s3_object_key}"
    buildspec       = "buildspec.yml"
  }

  artifacts {
    type = "NO_ARTIFACTS"
  }

  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = var.build_image
    type                        = "LINUX_CONTAINER"
    privileged_mode             = true
    environment_variable {
      name  = "ENV_VAR_NAME"
      value = var.env_var_value
    }
  }

  service_role = aws_iam_role.codebuild_role.arn

  tags = {
    Name        = var.project_name
    Environment = var.environment
  }
}

resource "aws_iam_role" "codebuild_role" {
  name = "${var.project_name}-codebuild-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action    = "sts:AssumeRole"
        Principal = {
          Service = "codebuild.amazonaws.com"
        }
        Effect    = "Allow"
        Sid       = ""
      },
    ]
  })
}

resource "aws_iam_role_policy" "codebuild_policy" {
  name   = "${var.project_name}-codebuild-policy"
  role   = aws_iam_role.codebuild_role.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action   = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket"
        ]
        Resource = [
          "${var.s3_bucket_arn}/*",
          var.s3_bucket_arn
        ]
        Effect   = "Allow"
      },
      {
        Action   = "ecr:*"
        Resource = "*"
        Effect   = "Allow"
      },
      {
        Action   = "logs:*"
        Resource = "*"
        Effect   = "Allow"
      }
    ]
  })
}