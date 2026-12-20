# Acceptance Matrix

| Area | Acceptance evidence | Current status |
|---|---|---|
| Package and CLI | install + `astra doctor` | CI configured; runtime not yet exercised on user device |
| SQLite memory | persistence tests | implemented; CI pending for latest changes |
| Task lifecycle | legal/illegal transition tests | implemented |
| Checkpoint recovery | resume latest checkpoint after restart | checkpoint storage implemented; automatic resume orchestration pending |
| Tool safety | allowlist and approval tests | basic registry implemented |
| Workspace boundary | traversal and size-limit tests | basic boundary implemented; OS sandbox not implemented |
| Local inference | real GGUF CLI smoke test | adapter implemented; real model not tested |
| Offline guarantee | network-denial integration test | documented; enforcement not yet implemented |
| Agent loop | planner/executor/reviewer evaluation | role interfaces exist; full loop pending |
| Deep learning | reproducible LoRA benchmark | roadmap only; no training performed |
| Release security | SBOM, license scan, secret scan | pending |
