# Registry specification

## Skill entry
```yaml
id: python-debugging
name: Python Debugging
description: Diagnose Python runtime and test failures.
path: modules/06-debug-refactor-test.md
triggers: [python, traceback, exception, pytest, debugging]
risk: low
load: on_demand
```

## Plugin/integration entry
```yaml
id: github
name: GitHub
kind: connector
capabilities: [read_repository, create_pull_request]
scopes: [repository]
approval:
  read: user_or_workspace_policy
  write: explicit_user_intent
availability: host_managed
```

Registry entries describe capabilities; they do not grant permissions. Availability and scopes must be
confirmed by the host. Never place credentials in registry files.
