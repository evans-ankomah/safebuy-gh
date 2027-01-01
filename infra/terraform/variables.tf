variable "region" {
  description = "AWS region. See README.md before choosing: it decides where personal data is stored."
  type        = string
}

variable "environment" {
  description = "Short environment name, used in resource names."
  type        = string

  validation {
    condition     = contains(["dev", "staging"], var.environment)
    error_message = "Use dev or staging. Production is not designed yet."
  }
}
