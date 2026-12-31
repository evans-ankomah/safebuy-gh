terraform {
  required_version = ">= 1.14, < 2.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
  }

  # No backend yet. Choose remote state before the first apply: see README.md.
}

provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project     = "safebuy-gh"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
