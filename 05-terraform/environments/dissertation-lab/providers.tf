provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "AWS-Hybrid-Connectivity-Dissertation"
      Environment = "Dissertation-Lab"
      Researcher  = "Willian-Amaral"
      ManagedBy   = "Terraform"
    }
  }
}
