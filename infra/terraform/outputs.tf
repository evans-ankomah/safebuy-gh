output "media_bucket" {
  value = module.storage.bucket_name
}

output "database_endpoint" {
  value = module.database.endpoint
}

output "database_secret_arn" {
  description = "Secrets Manager entry that AWS creates and rotates for the database password."
  value       = module.database.secret_arn
}

output "cache_endpoint" {
  value = module.cache.endpoint
}

output "repository_urls" {
  value = module.registry.repository_urls
}
