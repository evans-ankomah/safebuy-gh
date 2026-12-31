# 0005: Private images with short-lived links

**Status:** Accepted, December 2026

## Context
Photos are evidence, and they can show faces, homes, addresses and locations. Ghana's Data Protection Act, 2012 (Act 843) applies to personal data.

## Decision
Keep images in private S3-compatible storage. The database holds a random storage key and a SHA-256 hash. The browser uploads and downloads through signed links that expire within minutes. Uploads are checked, stripped of metadata and re-encoded before anyone else can see them.

## Consequences
- The bucket is never public, and image traffic does not pass through the API.
- The hash shows whether evidence changed after it was uploaded.
- Until a file has been checked it must be treated as unsafe, which needs a "waiting for check" state in sprint 3.
- Retention periods and deletion requests still need rules (backlog F-6).
