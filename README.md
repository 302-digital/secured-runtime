# secured-runtime

[![publish](https://github.com/302-digital/secured-runtime/actions/workflows/publish.yml/badge.svg)](https://github.com/302-digital/secured-runtime/actions/workflows/publish.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/302-digital/secured-runtime/badge)](https://scorecard.dev/viewer/?uri=github.com/302-digital/secured-runtime)

Minimal, non-root, signed Alpine base images for production workloads.
Rebuilt weekly, scanned with Trivy, published with SBOM and provenance.

> Status: early version. Licensed under Apache-2.0, see [LICENSE](LICENSE).

## Images

All images live under `ghcr.io/302-digital/secured-runtime/`.

| Image | Purpose |
|---|---|
| `root` | Alpine base: user `app` (UID/GID 10001), no package manager, no setuid binaries |
| `root-build` | Same as `root` plus `apk`. Use only as `FROM` in build stages of derived images |
| `nginx-static` | nginx for static content, non-root, port 8080, `/healthz` |
| `node` | Node.js 24 LTS, no shell, no package manager, user `app` (10001). Built with apko; a stub package provides `/bin/sh` for Alpine dependencies |
| `python` | Python 3.12 (Alpine), no shell, no package manager, user `app` (10001). Install dependencies into a venv in a build stage and copy it over (see `examples/python-hello`) |
| `nginx-hardened` | nginx from Alpine, no shell, no package manager, port 8080, user `app` (10001), writes only to `/tmp`. No `HEALTHCHECK` (no shell, no wget): use Kubernetes probes on `/healthz` |
| `static` | Shell-less base (~300 KB) for static binaries (Go, Rust): no shell, no executables, user `app` (10001). Built with apko |

## Tags and pinning

- `3.23` moves to the latest build of the Alpine 3.23 series.
- `3.23-YYYYMMDD` is the build date (overwritten if published twice on the same day).
- Pin by digest in production: `ghcr.io/302-digital/secured-runtime/root:3.23@sha256:...`.

## Properties

- Runs as UID/GID 10001. Compatible with Pod Security `restricted`.
- No `apk` in the final images; the package database is kept so scanners can read the contents.
- All `setuid` and `setgid` bits are removed at build time.
- The nginx image writes only to `/tmp`: works with `readOnlyRootFilesystem` and an `emptyDir` on `/tmp`.

## Verifying images

```bash
cosign verify ghcr.io/302-digital/secured-runtime/root:3.23 \
  --certificate-identity-regexp 'https://github.com/302-digital/secured-runtime/\.github/workflows/publish\.yml@.*' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

## Running with a restricted profile

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  runAsGroup: 10001
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities: { drop: [ALL] }
  seccompProfile: { type: RuntimeDefault }
```

## Adding an image

1. Create `images/<name>/Dockerfile` with `FROM ${ROOT_BUILD}` (the `root-build` image).
2. Install packages with `apk add --no-cache`.
3. Make `/usr/local/sbin/sr-harden` the last `RUN`, then set `USER 10001:10001`.
4. Add the image to the `ci` and `publish` workflows.

## Comparison with Docker Hardened Images

A snapshot from 2026-12-09, Alpine 3.23 variants of both sides, one scanner (Trivy 0.77.0) and one
vulnerability database for every image. Both sides report zero HIGH/CRITICAL findings on current builds, so the
differences are elsewhere:

| | secured-runtime | DHI (`dhi.io`) |
|---|---|---|
| static | 0.7 MB, no shell, user 10001 | 0.7 MB, no shell, user 65532 |
| node 24 | 76 MB, no shell, user 10001 | 118 MB, no shell, user 1000 |
| nginx | 9.5 MB, no shell, user 10001 | 18 MB (`1-alpine3.23`), shell present, user 65532 |

Notes:
- Compare current tags only. An old DHI tag (`nginx:1.28-alpine3.23`, built in March) shows dozens of findings,
  which says something about the age of that tag, not about the project.
- Package versions differ between the images, so counts are only comparable at a given point in time.
- DHI is a vendor product with its own support terms and a larger catalog; this project is a small set of images
  for our own workloads, published for anyone who finds them useful.
- Reproduce it: the manual `compare-dhi` workflow (needs a Docker Hub token to log in to `dhi.io`) writes the full
  table, including build dates and the OS Trivy detected, to the run summary.

## Layout

```
images/root/           root and root-build (one Dockerfile, two targets)
images/nginx-static/   example derived image
hardened/static/       apko config for the shell-less static image
hardened/node/         apko config for the shell-less Node.js image
hardened/nginx/        apko config for the shell-less nginx image
hardened/python/       apko config for the shell-less Python image
hardened/packages/     melange stub package that provides /bin/sh without a shell
examples/go-hello/     Go service on the static image (static binary, health check without a shell)
examples/rust-hello/   Rust service on the static image (musl, std only)
examples/python-hello/ Python service on the python image (venv built in a separate stage)
.github/workflows/     ci (lint, build, Trivy, smoke tests) and publish (push, sign, attest)
docs/decisions.md      design decisions
```

See [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

## Example: a Go service on `static`

```dockerfile
FROM golang:1.27-alpine3.23 AS build
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app .

FROM ghcr.io/302-digital/secured-runtime/static:3.23
COPY --from=build /out/app /app
ENTRYPOINT ["/app"]
```

There is no shell and no `curl` in `static`, so a `HEALTHCHECK` has to be a command the binary runs itself
(see `examples/go-hello`). Kubernetes probes do not need this.
