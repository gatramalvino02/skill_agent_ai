# Engine architecture

## Components
- **Policy Engine:** resolves instruction precedence and risk gates.
- **Task Router:** classifies intent/complexity and recommends relevant skills.
- **Context Engine:** retrieves project state and applies progressive disclosure.
- **Skill Registry:** indexes domain instructions and metadata.
- **Plugin Registry:** records external integrations, capabilities, scopes, and approval requirements.
- **Verification Engine:** runs project checks and reports evidence/status.
- **Memory Engine:** maintains durable project state with provenance.

## Data flow
Request → requirement ledger → task classification → relevant context/skills/tools → execution
→ verification evidence → compliance mapping → concise report.

## Boundaries
The Python helper is deterministic and local. It does not control an LLM's hidden reasoning and cannot
guarantee host-level enforcement. Host adapters may add hooks and permissions where supported.
