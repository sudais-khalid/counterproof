# Linux environment for the review experiments (December 2026). It reproduces the evaluation
# on a second operating system and avoids the Windows Application Control policy that blocks
# the native extensions of libcst and Hypothesis on the authors' workstation.
FROM node:24-bookworm-slim AS node
FROM python:3.13-slim-bookworm
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
 && apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir uv==0.11.21 \
 && git config --global user.email "eval@example.invalid" && git config --global user.name "eval" \
 && git config --global --add safe.directory '*'
WORKDIR /work
# The project is copied in at run time (see run_in_docker.sh), then: uv sync and npm ci.
