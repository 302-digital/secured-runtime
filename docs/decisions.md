# Design decisions

- **Base:** Alpine, one root for all images, pinned by digest. glibc-only workloads get a separate leaf outside this tree.
- **User:** `app`, UID/GID 10001, shell `nologin`, `HOME=/home/app`. The number is fixed so Pod Security `restricted` can verify `runAsNonRoot`.
- **Two targets from one Dockerfile:** `root-build` (with `apk`) is only a parent for derived images; `root` strips `apk` and setuid bits in an extra layer, so lower layers stay shared.
- **Hardening step:** every image ends with `sr-harden`, which removes setuid/setgid bits and the package manager but keeps `/lib/apk/db` so scanners see the contents.
- **Tags:** moving series tag plus a date tag. The date tag is overwritten if the images are published twice on the same day, so consumers pin digests, not tags.
- **Publishing:** GitHub Actions only after lint, build, Trivy and smoke tests pass. Images are signed with cosign (keyless) and carry provenance and SBOM.
- **Architectures:** `linux/amd64` and `linux/arm64` (built with QEMU for now, native arm64 runners later).
- **Hardened line:** shell-less images are built with apko from Alpine packages (`hardened/`). `static` is the first one: no shell, no executables, user `app`. `/etc/alpine-release` is kept so scanners detect the OS. Alpine's `nginx` package depends on `/bin/sh`, so a shell-less nginx needs a stub package and is not part of this line yet.
- **Out of scope for now:** admission-time signature checks, VEX documents, shell-less nginx.
