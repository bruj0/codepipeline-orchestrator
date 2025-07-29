terraform {
  backend "s3" {
    bucket         = "tfstate-swift-poc" # Will need to be created manually or via script
    key            = "terraform/state/dev"
    region         = "eu-central-1"
    encrypt        = true
    dynamodb_table = "terraform-lock-swift-poc" # For state locking
  }
}
