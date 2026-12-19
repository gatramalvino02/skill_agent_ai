# Module 13: Containers, CI/CD & Shell Automation

Loaded for Dockerfiles, Compose files, CI pipelines, deploy configs, and Bash/PowerShell automation scripts.

## 1. Lean & Reproducible Containers

- Use multi-stage builds and minimal pinned base image tags (avoid unpinned `:latest`).
- Order Dockerfile layers for cache hit rate (copy manifests -> install dependencies -> copy source).
- Run containers as a non-root user and pair with `.dockerignore` excluding `.git`, `node_modules`, `.env`, and build caches.

## 2. Idempotent, Cross-OS CI & Scripts

- Keep CI workflows and scripts idempotent, fail-fast (`set -euo pipefail` in Bash; `$ErrorActionPreference = "Stop"` in PowerShell), and non-interactive (`CI=true`, `--yes`).
- Cache dependencies in CI and separate fast static/unit jobs from slower integration/deploy stages.
- Never print secrets in logs; document required env vars in `.env.example`.
