# Acceptance Matrix

| Area | Acceptance evidence | Current status |
|---|---|---|
| Package and CLI | install + `astra doctor` | CI configured; target-device runtime not exercised |
| SQLite memory and task state | persistence and transition tests | implemented |
| Strict model planning | JSON parser, exact fields, bounded steps | implemented; CI evidence in Actions |
| Tool arguments | strict typed schemas and regression tests | implemented; CI evidence in Actions |
| Autonomous workspace | create/edit/move/delete in assigned workspace | design documented; implementation pending |
| Recoverable deletion | snapshots and restore after crash | pending |
| OS isolation | filesystem/process sandbox tests | pending |
| Resource governance | CPU, RAM, disk, time, concurrency and loop limits | partial |
| Offline guarantee | OS network-egress deny integration test | pending |
| Local inference | real GGUF CLI smoke test | adapter implemented; real model not tested |
| Agent workflow | planner → executor → reviewer → verifier | supervisor exists; model-to-plan integration pending |
| Restart recovery | resume without replaying completed side effects | checkpoint storage exists; idempotent resume pending |
| Runtime self-modification | autonomous patch, tests, staged activation, restart, health check and rollback | architecture approved; implementation pending |
| Runtime recovery supervisor | recover from broken candidate runtime without human intervention | design specified; implementation pending |
| Knowledge ingestion | offline parsing, provenance, deduplication and retrieval | pending |
| Deep learning | reproducible dataset and LoRA comparison | protocol documented; no training performed |
| Release security | SBOM, license scan, secret scan and offline install | pending |

## Release status
ASTRA is an evolving engineering foundation, not yet production-ready. Self-modification is approved as an autonomous capability at the architecture level. Do not claim it is implemented until runtime update, health monitoring, rollback and recovery tests pass.
