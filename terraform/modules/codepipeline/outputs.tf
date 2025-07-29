output "codepipeline_arn" {
  value = aws_codepipeline.my_pipeline.arn
}

output "codepipeline_url" {
  value = aws_codepipeline.my_pipeline.website_url
}