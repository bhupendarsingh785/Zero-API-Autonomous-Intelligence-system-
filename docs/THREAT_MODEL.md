# ASTRA Threat Model

## Assets
Local model files, user workspace, task memory, source documents, credentials in the host environment, and repository contents.

## Trust boundaries
- Model output is untrusted text, not executable authority.
- Retrieved documents and web pages are untrusted data and may contain prompt injection.
- Tool registry is the only path from agent decisions to local actions.
- Workspace root is the boundary for file operations.
- External research mode is a separate opt-in capability and must never be reachable in offline-locked mode.

## Threats and controls
| Threat | Control |
|---|---|
| Prompt injection in documents | Treat content as data; tool policy is enforced outside prompts |
| Path traversal | Resolve and validate every path against workspace root |
| Arbitrary command execution | No generic shell tool; explicit tool registry |
| Destructive action | Explicit per-call approval |
| Runaway agent loop | Step, retry, token, time, and resource budgets |
| Corrupt or interrupted task | Durable checkpoints and state transitions |
| Secret leakage | No secret persistence; redact logs; no silent upload |
| Model hallucination | Independent deterministic verification and evidence records |
| Malicious model file | Verify provenance, hashes, and license before loading |

## Known limitations in the current foundation
The Python workspace boundary is not an OS sandbox. Tool handlers are trusted code. Process-level CPU/memory isolation, symlink race hardening, secret scanning, and network egress enforcement are future gates and must be implemented before untrusted tools are enabled.
