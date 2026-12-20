# ASTRA Master Engineering Roadmap

## Product objective
Build a local-first autonomous intelligence system that understands goals, plans, acts, learns from verified outcomes, improves its own code and runtime, and recovers from failure.

## One governing principle
**ASTRA may autonomously do whatever is necessary within its assigned user-owned environment and resource budget to achieve the user's goals, provided it does not compromise the user's safety, privacy, ownership, or other people's rights.**

This principle is enforced by the runtime and operating-system boundary, not by asking the model to remember a checklist.

## Autonomy scope
- Create, edit, move, archive and delete its workspace files.
- Create, retire and coordinate agents.
- Modify project code and its own runtime.
- Run tests, diagnose failures, revise code and repeat.
- Update memory, indexes, datasets and evaluation records.
- Select among installed, verified local models and tools.
- Plan, schedule, resume and re-plan tasks without routine approval.

## Autonomous self-modification
ASTRA is explicitly authorized to modify its own running-runtime code and configuration. It may design and apply patches, migrate its local state, restart components, and switch to a new runtime version without asking for per-change human approval.

The runtime must make this capability robust:
- Maintain a small independent recovery supervisor that is not overwritten by the candidate runtime.
- Apply changes through versioned snapshots and atomic activation; never leave half-written executable files active.
- Run syntax, unit, integration, security-boundary and task-regression tests before activation.
- Activate in a replaceable child process or staged runtime; monitor health and automatically roll back on failed startup, failed health checks, or critical regression.
- Keep the last known-good runtime and recovery instructions available offline.
- Record patch, test evidence, activation, rollback and migration events locally.
- Permit repeated autonomous repair attempts within bounded time, CPU, memory and disk budgets.
- A global owner-controlled stop/recovery switch remains available.

This is not a requirement for human approval. It is autonomous change with automatic verification and recovery.

## Environment boundary
ASTRA's assigned environment is the autonomous action zone. It does not infer ownership of arbitrary host paths, other people's data, credentials, external accounts or production systems. Those resources are outside the default zone.

- Dedicated workspace and OS-level sandbox; no implicit access to the host home directory.
- Offline-locked mode has no network egress; no hosted AI APIs, API keys, local HTTP inference server, silent uploads or telemetry.
- Model-generated arbitrary shell commands are not accepted; use typed capabilities and bounded process adapters.
- Enforce CPU, RAM, disk, time, concurrency and loop budgets.
- Destructive workspace operations are autonomous but recoverable from snapshots.
- External publication, purchases, credentials and production-system changes are not implicitly authorized.

## Target architecture
- CLI first; optional local UI later.
- Orchestrator: planning, delegation, deadlines, budgets, cancellation, checkpoints and recovery.
- Cognitive roles: planner, researcher, implementer, reviewer, verifier and learner.
- Inference: local CLI adapter; model manifest with hash, quantization, context, license and provenance.
- Memory: SQLite tasks, event history, retrieval and checkpoints.
- Capability runtime: typed tools, workspace boundary, OS isolation and audit.
- Runtime Evolution Manager: candidate build, tests, staged activation, health monitoring and automatic rollback.
- Learning: licensed/consented datasets, offline evaluation and optional measured LoRA.

## Phase gates
### P0 Foundation
Package, CLI, configuration, SQLite, logs and CI.
### P1 Autonomous workspace
Read/write/move/delete, atomic writes, snapshots, restore, cancellation and crash recovery.
### P2 Real local inference
GGUF manifest, CLI compatibility, prompt budgets, strict plan parsing and real target-device smoke test.
### P3 Reliable agent loop
Planner → executor → reviewer → verifier; bounded retries and restart-safe resume.
### P4 Knowledge and research
Offline ingestion, provenance, deduplication, chunking and retrieval. Browser research is separate opt-in and unavailable in offline-locked mode.
### P5 Evaluation
Golden task set, repeated-run reliability, latency, memory, tool errors, safety incidents and regression metrics.
### P6 Deep learning
Licensed, consented, non-sensitive trajectories; secret redaction; deduplication; train/validation/test split; versioned datasets; LoRA only when hardware and data quality justify it.
### P7 Autonomous runtime evolution
Self-edit, self-test, staged activation, health checks, automatic rollback and recovery without routine human approval.
### P8 Packaging
Portable install, hardware profiles, SBOM, license inventory, offline install and recovery documentation.

## Required metrics
Task success; five-run repeatability; boundary escapes (zero); unrecoverable data loss (zero); recovery success; invalid tool-call rate; p50/p95 latency; peak RAM; tokens/second; evidence coverage; regression rate.

## Definition of done
Implementation, success/failure/boundary tests, green CI, matching docs, no hosted inference dependency and reproducible verification evidence.
