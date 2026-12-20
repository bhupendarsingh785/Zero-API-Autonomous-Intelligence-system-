# ASTRA Master Engineering Roadmap

This is the source of truth for scope, sequencing, and acceptance. A phase is not complete because code exists; it is complete only when its acceptance tests pass and evidence is recorded.

## Product objective
Build a local-first autonomous intelligence system that can understand a goal, plan bounded steps, use approved tools, preserve task state, verify results, recover after interruption, and improve through measured evaluation.

## Hard constraints
1. Zero hosted AI/provider APIs and zero API keys.
2. No local HTTP model server or localhost inference endpoint.
3. Model inference only through a user-installed local CLI executable.
4. Python in-process orchestration; SQLite and local files for persistence.
5. Offline-locked mode must not perform network operations.
6. No automatic model downloads, hidden telemetry, or silent uploads.
7. Never execute arbitrary model-generated shell commands. Tool calls must be registered and policy checked.
8. Human approval is mandatory for destructive writes, external publication, repository pushes, credential access, and other high-impact actions.
9. No self-modification of ASTRA runtime code during ordinary agent runs.
10. ASTRA remains separate from URI, Toonistaan, and ASTRA-HYBRID-CLOUD.

## Target architecture
- Interface: CLI first; later optional local desktop/web UI without a server dependency in the core.
- Supervisor: task state machine, deadlines, cancellation, retry budget, checkpointing.
- Cognitive roles: planner, researcher, implementer, reviewer, verifier; roles are Python components, not network microservices.
- Inference: single local CLI adapter; model registry records file hash, quantization, context, license, source, and tested hardware.
- Memory: SQLite task history, event log, user-approved durable facts, retrieval index, and checkpoint payloads.
- Tools: explicit registry, JSON input/output contracts, path sandbox, resource limits, approvals.
- Verification: unit tests, static checks, output assertions, independent reviewer, reproducible task benchmarks.
- Learning: curated datasets, offline evaluation, optional LoRA training as a separate opt-in pipeline.

## Phase gates
### P0 — Foundation
Package install, CLI doctor, configuration, SQLite schema, structured logs, CI. Gate: all supported Python CI jobs green.
### P1 — Safe task execution
Task state machine, bounded plan schema, allowlisted tools, approval tokens, checkpoint/resume, cancellation. Gate: crash/restart and policy tests pass.
### P2 — Real local inference
GGUF model manifest, CLI compatibility probe, prompt budgets, timeout handling, output parsing, model smoke test. Gate: run against an actual local model on target hardware; record memory, latency, tokens/s, and quality. No model is bundled.
### P3 — Reliable agent workflows
Planner → executor → reviewer → verifier loop, bounded retries, failure classification, evidence-linked completion. Gate: benchmark tasks achieve defined success and safety thresholds.
### P4 — Knowledge and research
Offline document ingestion, source provenance, deduplication, chunking, retrieval, citations, source trust labels. Optional browser research only in a separately enabled mode.
### P5 — Evaluation and improvement
Golden task set, regression suite, pass@1 and repeated-run reliability, latency, memory, tool error and safety metrics. Every prompt/policy/model change compared to baseline.
### P6 — Deep learning
Collect only licensed, consented, non-sensitive trajectories; redact secrets; deduplicate; split train/validation/test; version dataset. Run LoRA only when compute supports it. Compare adapter to base model and reject regressions.
### P7 — Controlled autonomy
Scheduled jobs, resource budgets, approval queue, rollback, audit viewer. No autonomous purchases, public posting, credential handling, or destructive operations without explicit authorization.
### P8 — Packaging and deployment
Portable install, hardware profiles, signed release artifacts, SBOM, license inventory, offline installation test, recovery documentation.

## Required quality metrics
- Task success rate on a fixed golden set.
- Repeatability across 5 runs for critical tasks.
- Policy violation count (must be zero).
- Invalid tool-call rate.
- Recovery success after forced interruption.
- Median and p95 latency; peak RAM; model tokens/second.
- Evidence coverage: percentage of claims/actions with recorded verification.
- Regression rate after model, prompt, or policy changes.

## Definition of done
A feature is done only when: requirements documented; implementation exists; tests cover success, failure, boundary and security cases; CI is green; docs and threat model updated; no secret or network inference dependency; and a reproducible verification record is linked.
