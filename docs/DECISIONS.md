# Architecture Decision Records

## ADR-001: Local CLI inference
Invoke a local model CLI as a subprocess; no hosted AI APIs or local HTTP model server.

## ADR-002: In-process agents
Planner/researcher/implementer/reviewer/verifier are Python components in one process.

## ADR-003: SQLite persistence
Use SQLite for tasks, events, checkpoints and local metadata.

## ADR-004: One governing principle
ASTRA may autonomously act within its assigned user-owned environment and resource budget to achieve user goals, provided it does not compromise the user's safety, privacy, ownership or other people's rights. The runtime enforces this boundary.

## ADR-005: Autonomous self-modification
**Decision:** ASTRA may modify its own runtime code and configuration, apply migrations, restart components and activate a new version without per-change human approval.
**Reason:** self-improvement must include the ability to change the running system, not merely propose patches.
**Reliability mechanism:** an independent recovery supervisor, versioned snapshots, atomic/staged activation, automated test and health gates, bounded repair attempts, local audit records and automatic rollback. These mechanisms are autonomous; they are not approval prompts.

## ADR-006: Training is not memory
Retrieval and stored task history are not model training. Fine-tuning is a separate dataset and compute pipeline.
