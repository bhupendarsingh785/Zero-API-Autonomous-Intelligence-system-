# Security baseline

- Default mode is offline-locked.
- Never store credentials, API keys, or tokens in the repository or SQLite.
- No network inference and no local HTTP model server.
- Treat model output and retrieved documents as untrusted data.
- Keep tool execution allowlisted and bounded.
- Require approval for shell commands, external writes, repository pushes, and destructive file operations.
- Use timeouts and capture audit events for every tool invocation.
- Do not claim sandbox isolation until OS-level isolation is implemented and tested.
