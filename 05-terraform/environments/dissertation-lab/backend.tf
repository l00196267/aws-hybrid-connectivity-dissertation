terraform {
  backend "s3" {
    bucket       = "dissertation-tfstate-[REDACTED-AWS-ACCOUNT-ID]"
    key          = "dissertation-lab/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}
