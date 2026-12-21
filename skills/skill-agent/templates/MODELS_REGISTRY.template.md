# MODELS_REGISTRY.md — Persistent User Model Inventory & Routing Table

status: UNCONFIGURED
host_agent: AUTO_DETECT
updated_at: YYYY-MM-DD

> **Agent Rule**: If `status: UNCONFIGURED`, ask the user ONCE for a **screenshot** (or text list) of all models + thinking options available in their AI app, fill the table below, and set `status: CONFIGURED`. Always reference exact model names below when recommending switches in `"gas jalankan step by step"` or `"jalankan sekaligus tanpa membuat kesalahan"`.

## Available Models by Tier

| Tier | Model Name (Exact UI Label) | Thinking / Reasoning Effort | Best Assigned Tasks |
| :--- | :--- | :--- | :--- |
| **LIGHT** (Fast / Token-Saver) | _Pending screenshot_ | Off / Low | Boilerplate, docs, rename, formatting, simple CRUD, test stubs |
| **BALANCED** (Daily Workhorse) | _Pending screenshot_ | Medium | Feature build, UI components, API routes, standard bugfixes |
| **HEAVY** (Architect / One-Shot) | _Pending screenshot_ | High / Max | System architecture, Blueprinting, complex debug, security audit, One-Shot execution |
| **SPECIALIST** (Optional) | _None_ | Auto | Multimodal/Vision, ultra-long context, fast edit |

## Quick Routing Defaults
- **Step-by-Step Default (`[LIGHT]`)**: _Pending_
- **Step-by-Step Default (`[BALANCED]`)**: _Pending_
- **Step-by-Step Default (`[HEAVY]`)**: _Pending_
- **One-Shot Champion (`"jalankan sekaligus tanpa membuat kesalahan"`)**: _Pending_
