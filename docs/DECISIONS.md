# Architecture Decision Records

## ADR-001: Local CLI inference
**Decision:** invoke a local model CLI as a subprocess.
**Reason:** preserves the Zero-API constraint and avoids HTTP model services.
**Trade-off:** CLI startup overhead and model-specific flags; adapter must validate compatibility.

## ADR-002: In-process agents
**Decision:** planner/researcher/coder/reviewer are Python objects in one process.
**Reason:** no service mesh, API endpoints, or distributed runtime required.
**Trade-off:** a process crash affects the task; SQLite checkpoints and restart recovery mitigate this.

## ADR-003: SQLite persistence
**Decision:** SQLite for tasks, events, checkpoints, and local metadata.
**Reason:** portable, embedded, zero-service storage.
**Trade-off:** concurrency is bounded; WAL and short transactions are required as usage grows.

## ADR-004: No unrestricted self-modification
**Decision:** agent-generated code changes are proposals only. Tests and explicit human approval are required before applying changes.
**Reason:** prevents prompt injection and model errors from silently changing the trusted runtime.

## ADR-005: Training is not memory
**Decision:** retrieval and stored task history are not described as training. Fine-tuning is a separate data and compute pipeline.
**Reason:** avoids false claims about model weight updates and ensures measurable improvement.
