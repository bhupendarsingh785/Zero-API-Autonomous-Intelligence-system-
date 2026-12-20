# Architecture Decision Records

## ADR-001: Local CLI inference
**Decision:** invoke a local model CLI as a subprocess.
**Reason:** preserves Zero-API and avoids HTTP model services.
**Trade-off:** CLI startup overhead and model-specific flags; adapter validates compatibility.

## ADR-002: In-process agents
**Decision:** planner/researcher/implementer/reviewer/verifier are Python components in one process.
**Reason:** no service mesh, API endpoints, or distributed runtime required.
**Trade-off:** process crash affects the task; durable checkpoints and restart recovery mitigate this.

## ADR-003: SQLite persistence
**Decision:** SQLite for tasks, events, checkpoints and local metadata.
**Reason:** portable embedded storage.
**Trade-off:** concurrency is bounded; WAL and short transactions are required.

## ADR-004: One governing principle, enforced by the harness
**Decision:** ASTRA may autonomously act within its explicitly assigned, user-owned workspace and resource budget to achieve user goals, provided it does not compromise the user's safety, privacy, ownership or other people's rights.
**Reason:** routine per-action prompts inside a dedicated workspace frustrate useful autonomy. A hard runtime boundary is more reliable than a long prompt checklist.
**Implementation:** workspace-scoped capabilities, OS sandbox, offline network policy, resource ceilings, snapshots, recovery and a stop switch. The model cannot grant itself host privileges or expand the autonomous zone.

## ADR-005: Self-improvement in a separate working tree
**Decision:** ASTRA may edit and test its project code in a separate working tree, but runtime/trust-boundary changes activate only after tests, evaluation, snapshot and controlled restart.
**Reason:** allows genuine iterative engineering without allowing a faulty or injected plan to silently replace the running security boundary.

## ADR-006: Training is not memory
**Decision:** retrieval and stored task history are not model training. Fine-tuning is a separate dataset and compute pipeline.
**Reason:** avoids false claims about weight updates and ensures measurable improvement.
