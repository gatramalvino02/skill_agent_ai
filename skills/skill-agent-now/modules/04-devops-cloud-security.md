# Module 04 — DevOps, Cloud Deployment & Security Hardening

## Containers & CI/CD
- Use pinned multi-stage Docker builds, minimal base images, non-root runtime users, `.dockerignore`, and explicit healthchecks.
- Make CI/CD pipelines fail-fast: lint/typecheck -> unit/integration tests -> build artifact -> deploy gate.
- Keep infrastructure & deploy scripts idempotent and validate required env vars at boot (fail-loud startup check).

## Security & OWASP Audit Checklist
- **Secrets**: Zero hardcoded keys, tokens, passwords, or private URLs in code, logs, or git history.
- **Injection**: Parameterized queries only; never pass unsanitized user strings into `shell=True`, `eval`, or raw SQL.
- **Web/API**: Configure strict CORS, CSRF/SameSite cookies, rate limiting on auth/expensive routes, SSRF URL allowlists, and safe file-upload size/MIME/path-traversal checks.
