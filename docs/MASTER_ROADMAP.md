# ASTRA Master Engineering Roadmap

This is the source of truth for product scope, sequencing, and acceptance. A phase is complete only when its acceptance tests pass and evidence is recorded.

## Product objective
Build a local-first autonomous intelligence system that can understand goals, plan, act, learn from verified outcomes, improve its own workspace and project code, recover from failure, and operate with minimal routine human intervention.

## The single governing principle
**ASTRA may autonomously do whatever is necessary inside its explicitly assigned, user-owned workspace and resource budget to achieve the user's goals, provided it does not compromise the user's safety, privacy, ownership, or other people's rights.**

This is the one governing principle. It is enforced by the runtime and operating-system boundary, not by asking the model to remember instructions. It is not a list of conversational restrictions.

## What autonomy means in practice
- Freely create, edit, reorganize, archive, and delete files inside ASTRA's dedicated workspace.
- Create, retire, and coordinate specialist agents; plan and re-plan tasks without routine approval.
- Modify project code in a disposable working tree, run tests, inspect failures, and iterate.
- Maintain its own memory, indexes, datasets, evaluation results, and recovery snapshots.
- Select local models and tools from the installed, verified inventory; no silent downloads.
- Schedule and resume bounded tasks; stop or re-plan when evidence shows the current approach is failing.
- Learn from verified outcomes and benchmark changes before adopting them.

## The boundary that makes autonomy durable
The assigned workspace is the autonomous action zone. ASTRA may perform reversible and destructive operations there without per-action prompts because the workspace is isolated and recoverable. It cannot infer ownership of arbitrary host paths, other people's data, credentials, external accounts, or production systems. Those resources are outside the autonomous zone unless explicitly provisioned by the owner.

The runtime must enforce:
- A dedicated workspace root, OS-level sandbox, and no implicit access to the host home directory.
- Network disabled in offline-locked mode; no hosted model APIs, API keys, local HTTP inference server, silent uploads, or telemetry.
- No arbitrary model-generated shell commands. Use typed registered capabilities and bounded process adapters.
- Resource ceilings, task deadlines, cancellation, loop circuit breakers, and a global stop switch.
- Snapshots / transactional writes for destructive workspace operations, with recovery tested.
- External publication, credential use, purchases, and changes to external/production systems are not inside the default autonomous zone.
- Agent-generated runtime changes are developed in a separate working tree, tested and benchmarked, then activated by a controlled restart with rollback. ASTRA cannot silently rewrite the running trust boundary.

## Target architecture
- Interface: CLI first; later optional local UI.
- Orchestrator: goal decomposition, planning, delegation, deadlines, budgets, cancellation, checkpoints and recovery.
- Cognitive roles: planner, researcher, implementer, reviewer, verifier and learner; Python components, not network microservices.
- Inference: local CLI adapter; model manifest records hash, quantization, context, license, provenance and tested hardware.
- Memory: SQLite task/event history, user-approved durable facts, retrieval index and checkpoints.
- Capability runtime: typed tools, workspace boundary, resource limits, OS isolation and audit trail.
- Verification: deterministic tests, independent review, evidence-linked completion and golden benchmarks.
- Learning: curated licensed/consented datasets, offline evaluation, optional LoRA as a separate measured pipeline.

## Phase gates
### P0 — Foundation
Package, CLI, configuration, SQLite, structured logs and CI. Gate: all supported Python CI jobs green.
### P1 — Autonomous workspace
Workspace-scoped read/write/move/delete, atomic updates, snapshots, restore, task checkpoints and cancellation. Gate: traversal, symlink, crash-recovery and deletion-restore tests pass.
### P2 — Real local inference
GGUF manifest, CLI compatibility probe, prompt budgets, timeout and strict plan parsing. Gate: actual local model tested on target hardware; record RAM, latency, tokens/s and quality.
### P3 — Reliable agent loop
Planner → executor → reviewer → verifier; delegation, bounded retries, failure classification and restart-safe resume. Gate: golden task success and safety thresholds pass.
### P4 — Knowledge and research
Offline ingestion, provenance, deduplication, chunking, retrieval and citations. Optional browser research is separate and opt-in; never reachable in offline-locked mode.
### P5 — Evaluation and improvement
Golden task set, repeated-run reliability, latency, memory, tool errors, safety incidents and regression metrics. Compare every prompt, policy and model change to baseline.
### P6 — Deep learning
Use only licensed, consented, non-sensitive trajectories; redact secrets; deduplicate; split train/validation/test; version datasets. Run LoRA only when hardware and dataset quality justify it. Compare adapter against base model and reject regressions.
### P7 — Graduated autonomy
Expand capability based on successful evaluations, not model confidence alone. Enforce workspace isolation, resource ceilings, rollback and stop controls continuously.
### P8 — Packaging
Portable installation, hardware profiles, SBOM, license inventory, offline install test and recovery documentation.

## Required quality metrics
Task success; repeatability across five runs; unauthorized boundary escapes (zero); unrecoverable data loss (zero); recovery success; invalid tool-call rate; p50/p95 latency; peak RAM; tokens/second; evidence coverage; regression rate.

## Definition of done
Requirements documented; implementation exists; success, failure, boundary and security tests pass; CI is green; docs and threat model match code; no hosted inference dependency; and reproducible verification evidence is linked.
