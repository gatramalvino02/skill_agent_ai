# Plugins and integrations

A plugin/connector is an external capability exposed by the agent host (for example repository access,
email, calendar, issue tracking, or deployment). A skill is the procedure for using that capability well.

Rules:
- Keep integrations optional and host-managed.
- Record capability, scope, availability, and approval requirements.
- Never store API keys/tokens in this directory.
- Check the host's connection state before promising an action.
- Require explicit approval for external side effects.
- Provide a manual fallback only when safe and clearly label it.

See `registry.example.json` for a sample registry.
