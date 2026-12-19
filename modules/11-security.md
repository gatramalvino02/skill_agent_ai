# Module 11: Security Audit & Hardening

Loaded for `/audit`, authentication, authorization, payments, public endpoints, or pre-release checks.

## 1. Security Checklist

1. **Secrets & Credentials**: Zero hardcoded API keys, JWT secrets, passwords, private keys, or committed `.env` files. Load secrets strictly from environment variables.
2. **Input Validation & Injection**: Validate all external inputs against strict schemas at trust boundaries. Use parameterized SQL/ORM queries, avoid unsafe `eval`/`exec`/shell interpolation, and sanitize rendered HTML against XSS.
3. **AuthN, Object AuthZ & Session Hygiene**: Verify both authentication AND object-level authorization (prevent IDOR). Use strong password hashing (`argon2`/`bcrypt`) and `HttpOnly` + `SameSite` + `Secure` cookies.
4. **Network, SSRF, CSRF & Rate Limits**: Validate outbound user-supplied URLs against internal/private IP ranges (SSRF), enforce CSRF protection on state-changing cookie endpoints, restrict permissive CORS (`*` with credentials), set explicit timeouts, and rate-limit sensitive/auth endpoints.
5. **Supply-Chain & Package Existence Guard**: NEVER install or import an unverified third-party package from memory. Verify exact package names in local manifests/lockfiles or registry search before adding dependencies to prevent slopsquatting/typosquatting.
6. **Error Hygiene**: Never expose stack traces, raw SQL errors, or secret fields in API responses.

## 2. `/audit` Output Format

Sort findings strictly by severity (`CRITICAL` -> `HIGH` -> `MEDIUM`) with exact `file:line`, exploit impact (`<=12` words), and minimal patch. Emit 1 line if clean.
