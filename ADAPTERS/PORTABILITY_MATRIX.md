# Portability matrix

This is a design checklist, not a guarantee of current product support.

| Capability | Host-neutral core | Host-specific work |
|---|---|---|
| Kernel/policy | Markdown | Install into host instruction location |
| Skills | Markdown + metadata | Skill discovery format |
| Plugins | Registry metadata | Connector availability/authentication |
| Hooks | Event-independent policy | Event schema and supported lifecycle |
| Verification | Python CLI | Runtime and command permissions |
| Memory | Markdown/JSON | Persistence and retrieval mechanism |

Before claiming compatibility, install in a clean test profile and verify: discovery, instruction loading,
skill loading, tool permissions, hook invocation, and uninstall/rollback.
