output "s3_bucket_name" {
  value = aws_s3_bucket.artifact_bucket.bucket
}

output "ecr_repository_url" {
  value = aws_ecr_repository.app_repository.repository_url
}

output "codepipeline_id" {
  value = aws_codepipeline.pipeline.id
}

output "codebuild_project_name" {
  value = aws_codebuild_project.build_project.name
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.cluster.name
}

output "ecs_service_name" {
  value = aws_ecs_service.service.name
}

# VPC Outputs
output "vpc_id" {
  description = "The ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "List of public subnet IDs"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "List of private subnet IDs"
  value       = aws_subnet.private[*].id
}

output "alb_dns_name" {
  description = "The DNS name of the load balancer"
  value       = aws_lb.alb.dns_name
}
