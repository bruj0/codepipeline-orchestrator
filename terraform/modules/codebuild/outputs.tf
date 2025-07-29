// filepath: /home/bruj0/projects/argo-cicd/infra-cloud-bp/terraform/modules/codebuild/outputs.tf
output "codebuild_project_name" {
  value = aws_codebuild_project.my_project.name
}

output "codebuild_project_arn" {
  value = aws_codebuild_project.my_project.arn
}

output "codebuild_project_id" {
  value = aws_codebuild_project.my_project.id
}