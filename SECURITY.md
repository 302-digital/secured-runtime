# Security policy

## Reporting a vulnerability

Please use GitHub private vulnerability reporting for this repository
(Security tab, "Report a vulnerability"). Do not open a public issue.

## Supported versions

The current and the previous Alpine series (for example `3.23` and `3.22`).
Older tags are not rebuilt.

## What we do

- Rebuild weekly and on demand when a fixed vulnerability affects an image.
- Block publication when Trivy finds fixable HIGH or CRITICAL vulnerabilities.
- Sign every image with cosign (keyless) and attach provenance and SBOM.

These are goals, not guarantees. We do not promise a fixed response time.
