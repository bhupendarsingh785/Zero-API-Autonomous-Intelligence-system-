# Acceptance Matrix

| Area | Acceptance evidence | Current status |
|---|---|---|
| Package and CLI | install + `astra doctor` | CI configured; runtime not yet exercised on user device |
| SQLite memory | persistence tests | implemented; latest prior CI passed |
| Task lifecycle | legal/illegal transition tests | implemented |
| Checkpoint recovery | resume latest checkpoint after restart | checkpoint storage implemented; automatic resume orchestration pending |
| Tool safety | allowlist, strict argument schema, approval tests | schema validation and regression tests added; OS sandbox pending |
| Model plan parsing | strict JSON, exact keys, bounded step count | parser and rejection tests added; latest CI pending |
| Workspace boundary | traversal and size-limit tests | basic boundary implemented; OS sandbox and symlink-race hardening pending |
| Local inference | real GGUF CLI smoke test | adapter implemented; real model not tested |
| Offline guarantee | network-denial integration test | documented; process-level egress enforcement not yet implemented |
| Agent loop | planner/executor/reviewer evaluation | bounded supervisor exists; model-to-plan-to-execution CLI integration pending |
| Checkpoint resume | restart and continue without replaying completed side effects | persistence exists; safe resume protocol pending |
| Deep learning | reproducible LoRA benchmark | protocol documented; no training performed |
| Release security | SBOM, license scan, secret scan | pending |

## Release blockers

Do not describe ASTRA as production-ready or fully autonomous until real local-model integration, OS-level isolation, offline network enforcement, restart-safe execution, adversarial tests, and device-specific performance measurements have evidence.
