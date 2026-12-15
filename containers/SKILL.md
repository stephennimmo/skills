---
name: containers
description: Container conventions. Use when writing or reviewing a Containerfile, .containerignore, or Podman Compose file, choosing a base image, building or running images with Podman, or managing containers from another tool such as Ansible.
---

Stack skills add their own build specifics on top of these rules (for example, the `quarkus` skill's JVM and native Containerfile templates).

## Podman

- Assume Podman, never Docker: `podman build`, `podman run`, `podman compose`.
- Name build files `Containerfile` (and `Containerfile.<variant>`, such as `Containerfile.native`), never `Dockerfile`.
- Name the ignore file `.containerignore`, never `.dockerignore`.
- Don't put a `version` key in Podman Compose files.

## Images

- Source every image from Red Hat registries: `registry.access.redhat.com/hi/...` (Red Hat Hardened Images, preferred), `registry.redhat.io`, `quay.io`.
- Red Hat Hardened Images are **distroless**: no shell, no package manager, no helper scripts such as `run-java.sh`. Don't `RUN` shell commands in the runtime stage; do that work in a build stage or before `podman build`.
- The default runtime user is **UID 65532**. Always `COPY --chown=65532:65532` and end with `USER 65532`.
- Use exec-form `ENTRYPOINT` only (`ENTRYPOINT ["/application"]`), never shell form.
