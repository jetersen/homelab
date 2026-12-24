#!/usr/bin/env bash
set -euo pipefail

# Bootstrap older job images, including the one building its replacement.
if ! command -v podman >/dev/null; then
  apt-get update
  apt-get install -y --no-install-recommends podman
fi
# Forgejo mounts Rocket's rootless Podman service at the Docker socket path.
export CONTAINER_HOST=unix:///var/run/docker.sock
podman version
echo "CONTAINER_HOST=$CONTAINER_HOST" >> "${GITHUB_ENV:?}"
