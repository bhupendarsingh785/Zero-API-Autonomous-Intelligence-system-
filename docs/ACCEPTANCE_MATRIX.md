# Acceptance Matrix

| Area | Acceptance evidence | Current status |
|---|---|---|
| Package and CLI | install + `astra doctor` | CI configured; target-device runtime not yet exercised |
| SQLite memory and task state | persistence and transition tests | implemented; CI evidence recorded in Actions |
| Strict model planning | JSON parser, exact fields, bounded step count | implemented; latest parser CI must be checked |
| Tool arguments | strict typed schemas, required keys, no unexpected keys | implemented; regression CI passed on schema commits |
| Autonomous workspace | create/edit/move/delete inside dedicated workspace | design documented; implementation pending |
| Recoverable deletion | snapshots/quarantine and restore after crash | pending |
| OS isolation | filesystem and process sandbox tests | pending; Python path validation alone is insufficient |
| Resource governance | CPU, RAM, disk, time, concurrency and loop limits | partial; full runtime enforcement pending |
| Offline guarantee | OS network-egress deny integration test | documented; enforcement pending |
| Local inference | actual GGUF CLI smoke test | adapter implemented; real model not tested |
| Agent workflow | planner → executor → reviewer → verifier | supervisor exists; model-to-plan-to-execution integration pending |
| Restart recovery | resume without replaying completed side effects | checkpoint storage exists; idempotent resume pending |
| Self-improvement | isolated working tree, tests, benchmark, rollback and controlled restart | design documented; implementation pending |
| Knowledge ingestion | offline parsing, provenance, deduplication and retrieval | pending |
| Deep learning | reproducible dataset and LoRA comparison | protocol documented; no training performed |
| Release security | SBOM, license scan, secret scan and offline install | pending |

## Release status

ASTRA is an evolving engineering foundation, not yet a production-ready autonomous system. The autonomy principle is approved at the architecture level. Do not claim autonomous file deletion, OS sandboxing, network isolation, self-modifying runtime, real-model inference or training until implemented and verified.
