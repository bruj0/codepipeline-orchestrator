// filepath: /home/bruj0/projects/argo-cicd/infra-cloud-bp/terraform/modules/ecr/outputs.tf
output "ecr_repository_url" {
  value = aws_ecr_repository.my_ecr.repository_url
}

output "ecr_repository_name" {
  value = aws_ecr_repository.my_ecr.name
}