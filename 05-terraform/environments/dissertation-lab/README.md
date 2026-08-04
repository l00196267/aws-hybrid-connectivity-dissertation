# Dissertation Laboratory Terraform Environment

This directory contains the root Terraform configuration for the AWS hybrid connectivity dissertation laboratory.

## Remote State

Terraform state is stored in an encrypted and versioned Amazon S3 bucket.

- Backend bucket: `dissertation-tfstate-[REDACTED-AWS-ACCOUNT-ID]`
- State key: `dissertation-lab/terraform.tfstate`
- Region: `eu-west-1`
- Locking: Native S3 lock file

## Authentication

Terraform uses the authenticated AWS CLI session for the IAM user `dissertation-admin`.

No access keys, passwords, state files or secret values must be committed to Git.

## Current Scope

The initial configuration validates:

- AWS authentication;
- provider installation;
- remote-state access;
- target AWS Region.

AWS networking resources will be added after backend validation.
