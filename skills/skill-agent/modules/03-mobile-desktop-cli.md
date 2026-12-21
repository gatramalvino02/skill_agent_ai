# Module 03 — Mobile, Desktop, CLI & Systems Engineering

## Mobile & Desktop (Flutter, React Native, Kotlin/Swift, Tauri, Electron)
- Respect main/UI thread budgets: offload heavy parsing, crypto, and file I/O to background workers/isolates.
- Handle offline/flaky network states, safe-area insets, OS permissions lifecycle, and app suspend/resume cleanly.
- Keep IPC bridges (Tauri/Electron) minimal and strictly typed; never expose unrestricted shell execution to renderer views.

## CLI & Systems (Python, Go, Rust, Node, C/C++)
- Support `--help`, deterministic exit codes (`0` success, non-zero failure), UTF-8 I/O, and cross-platform path handling (`pathlib` / `filepath` — never hardcode `/` or `\` assumptions, and quote paths with spaces).
- Stream large files/streams in chunks instead of loading unbounded data into RAM.
- Handle `SIGINT`/`SIGTERM` gracefully and clean up temporary files/subprocesses via context managers / `defer` / RAII.
