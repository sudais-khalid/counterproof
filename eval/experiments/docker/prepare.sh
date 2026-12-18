#!/bin/sh
# Inside the container: copy the project (mounted read-only at /src) and install it for Linux.
set -e
rm -rf /work/cp && mkdir -p /work/cp
cd /src && tar --exclude=.venv --exclude=node_modules --exclude='eval/experiments/.stryker' \
  --exclude='eval/experiments/.pylib' --exclude='.git' -cf - . | (cd /work/cp && tar -xf -)
cd /work/cp && uv sync --frozen --quiet
cd /work/cp/tests/fixtures/node && npm ci --silent --no-audit --no-fund
echo prepared
