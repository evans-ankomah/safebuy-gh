# Infrastructure

An AWS layout for later. **It has never been applied**, only formatted and validated. Applying it creates resources that cost money.

| Module | Creates |
|---|---|
| `network` | VPC, two public and two private subnets, the application security group |
| `storage` | Private, encrypted, versioned S3 bucket for images |
| `database` | Encrypted Postgres on RDS, reachable only from the application |
| `cache` | Redis-compatible Valkey on ElastiCache for the job queue |
| `registry` | A container image repository per service |

## Decide before the first apply

- **Remote state:** none is configured, so state would sit in a local file.
- **Compute:** what runs the containers is not chosen or defined yet.
- **Region:** this decides where personal data is stored. Check Ghana's Data Protection Act, 2012 (Act 843) first.
- **Queue durability:** the cache is a single node, so losing it loses waiting jobs.

## Check

```
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```
