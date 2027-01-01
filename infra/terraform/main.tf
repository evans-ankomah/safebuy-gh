locals {
  name = "safebuy-${var.environment}"
}

module "network" {
  source = "./modules/network"
  name   = local.name
}

module "storage" {
  source = "./modules/storage"
  name   = local.name
}

module "database" {
  source                    = "./modules/database"
  name                      = local.name
  vpc_id                    = module.network.vpc_id
  subnet_ids                = module.network.private_subnet_ids
  allowed_security_group_id = module.network.app_security_group_id
}

module "cache" {
  source                    = "./modules/cache"
  name                      = local.name
  vpc_id                    = module.network.vpc_id
  subnet_ids                = module.network.private_subnet_ids
  allowed_security_group_id = module.network.app_security_group_id
}

module "registry" {
  source   = "./modules/registry"
  name     = local.name
  services = ["api", "web", "worker"]
}
