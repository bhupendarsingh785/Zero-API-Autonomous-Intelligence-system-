# ASTRA Threat Model

## Governing principle
ASTRA may autonomously do whatever is necessary within its assigned user-owned environment and resource budget to achieve the user's goals, provided it does not compromise the user's safety, privacy, ownership or other people's rights. The runtime enforces this boundary.

## Assets and trust boundaries
Assets include workspace files, runtime code, local models, memory, datasets and source documents. Model output and retrieved content are untrusted. The assigned environment is the autonomous action zone. Arbitrary host paths, other people's data, credentials, external accounts and production systems are not implicitly part of it.

## Runtime self-modification
Self-modification is allowed without routine human approval. Principal failure modes and autonomous controls:

| Failure mode | Runtime control |
|---|---|
| Broken update prevents startup | Independent recovery supervisor and last-known-good runtime |
| Partial file replacement | Versioned staging and atomic activation |
| Regression after update | Automated unit, integration, security and golden-task tests |
| New runtime crashes after activation | Health monitoring and automatic rollback |
| Repeated repair loop | CPU/time/attempt budgets and circuit breaker |
| State migration corrupts memory | Versioned backups, migration validation and restore |
| Update changes security boundary | Independent invariant tests executed outside candidate runtime |

## Other threats and controls
| Threat | Control |
|---|---|
| Prompt injection / goal hijack | Treat retrieved content as data; capability checks outside prompts |
| Workspace deletion mistake | Autonomous deletion with recoverable snapshots |
| Path traversal / symlink escape | OS sandbox and race-resistant file operations |
| Arbitrary command execution | Typed capability registry and bounded process adapters |
| Resource exhaustion | CPU, RAM, disk, time, concurrency and loop budgets |
| Secret disclosure | No implicit credential mounts, redaction, no silent uploads |
| Offline mode network access | OS-level egress deny and integration tests |
| Interrupted task / duplicate side effects | Durable checkpoints and idempotency keys |
| Malicious model file | Hash, provenance, license review and local smoke test |

## Recovery supervisor
The recovery supervisor is a small independent component whose sole purpose is to restore a functioning ASTRA runtime after a failed self-update. It is not a second policy engine and does not require a human approval for ordinary recovery. It must remain separately versioned and have a tested recovery path.

## Current implementation gaps
The current repository does not yet implement runtime self-updating, atomic activation, health monitoring, automatic rollback, OS sandboxing, or network egress enforcement. Architecture approval is not implementation evidence.
