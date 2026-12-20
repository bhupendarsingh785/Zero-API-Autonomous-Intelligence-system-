# ASTRA — Zero-API Autonomous Intelligence System

ASTRA is a local-first autonomous agent system. Model inference runs through a local command-line process; agent orchestration runs in-process with Python, local files, and SQLite.

## Non-negotiable constraints
- No hosted AI APIs, API keys, paid inference, or remote model endpoints.
- No local HTTP model server; invoke the local model CLI as a subprocess.
- Offline-locked execution must perform no network access.
- Browser research, when explicitly enabled, is separate and must not upload private data or call remote AI inference.
- Tools use allowlists, bounded paths, timeouts, audit logs, and approval gates for risky writes or shell operations.
- Memory and retrieval are not model training. Fine-tuning is separate and must be benchmarked.

## Initial architecture
CLI → Supervisor / Task State Machine → Planner, Researcher, Coder, Reviewer agents.

Shared components: local CLI inference adapter, tool registry, policy gate, SQLite memory and checkpoints, verifier, evaluator.

## Project boundaries
This is the clean Zero-API ASTRA runtime. It is separate from ASTRA-HYBRID-CLOUD, URI, and Toonistaan. Legacy cloud, REST API, and TTS modules are not part of this runtime.

## Milestones
1. Safe orchestration and deterministic tests.
2. Real GGUF inference via local CLI.
3. Sandboxed tools, checkpoints, and recovery.
4. Curated learning data and benchmarked LoRA experiments only when justified by data and hardware.

No model is downloaded automatically. Review model provenance and license before using local weights.
