#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="procurex-tools-pdf"
CONTAINER_NAME="procurex-tools-pdf"
HOST_PORT=9022
CONTAINER_PORT=8002

cd "$(dirname "$0")"

echo "==> Building image: ${IMAGE_NAME}"
docker build -t "${IMAGE_NAME}" .

if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "==> Stopping running container: ${CONTAINER_NAME}"
    docker stop "${CONTAINER_NAME}"
fi

if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "==> Removing existing container: ${CONTAINER_NAME}"
    docker rm "${CONTAINER_NAME}"
fi

echo "==> Running container: ${CONTAINER_NAME} (host ${HOST_PORT} -> container ${CONTAINER_PORT})"
docker run -d \
    --name "${CONTAINER_NAME}" \
    -p "${HOST_PORT}:${CONTAINER_PORT}" \
    --restart unless-stopped \
    "${IMAGE_NAME}"

echo "==> Done. Service available at http://localhost:${HOST_PORT}"
