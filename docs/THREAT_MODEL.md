# ASTRA Threat Model

## Governing principle
ASTRA operates autonomously inside its explicitly assigned, user-owned workspace and resource budget, provided it does not compromise the user's safety, privacy, ownership or other people's rights. The runtime enforces this boundary; prompts are not security controls.

## Assets
User workspace, ASTRA working tree, local model files, memory database, source documents, datasets, credentials and external accounts.

## Trust boundaries
- Model output, retrieved documents and tool descriptions are untrusted data.
- The dedicated ASTRA workspace is the default autonomous action zone.
- Host files outside that workspace, credentials, external accounts and production systems are outside the default zone.
- The tool runtime and OS sandbox enforce the boundary independently of model decisions.
- Offline-locked mode has no network egress.

## Threats and controls
| Threat | Runtime control |
|---|---|
| Prompt injection / goal hijack | Treat content as data; independent capability checks |
| Accidental destructive edits | Workspace-only destructive operations; snapshots and tested restore |
| Path traversal / symlink escape | Canonical path checks plus OS sandbox and race-resistant file operations |
| Arbitrary command execution | Typed capability registry; no free-form model shell |
| Runaway loops / resource exhaustion | Step, time, CPU, memory, disk and concurrency budgets; circuit breaker |
| Secret disclosure | No implicit host credential mounts; secret redaction; no silent upload |
| Offline mode network access | OS-level egress deny and integration test |
| Faulty self-modification | Separate working tree, test/evaluation gate, snapshot and controlled restart |
| Interrupted task / duplicate side effects | Durable checkpoints, idempotency keys and restart-safe recovery |
| Malicious model / supply chain | Model hash, provenance, license review and local smoke tests |

## Autonomous workspace semantics
Inside the assigned workspace, ASTRA may create, modify, move, archive and delete files without routine prompts. Deletion must be recoverable through snapshots or a bounded quarantine/retention mechanism. The workspace must not include the host home directory, credential stores, arbitrary mounts or production data by default.

## External/high-impact boundary
Actions affecting other people, public systems, external accounts, purchases, credentials or production infrastructure are not implicitly authorized by workspace autonomy. They require separately provisioned access and an authorization mechanism outside model-generated reasoning.

## Known implementation gaps
The current Python path check is not an OS sandbox and does not yet provide race-resistant file operations. Network egress enforcement, snapshot/restore, resource isolation and complete secret scanning are not yet implemented. Do not claim production-grade autonomy until these gates have tests and evidence.
