# Deep Learning and Data Governance Protocol

## Do not confuse four different kinds of improvement
1. **Prompt/policy improvement:** change instructions and constraints; model weights do not change.
2. **Retrieval/memory:** store facts, source documents, and prior task outcomes; model weights do not change.
3. **Supervised fine-tuning:** train adapter/model weights on approved examples.
4. **Preference or reinforcement learning:** optimize behavior from ranked outcomes/rewards; requires a reliable evaluator and significantly more careful controls.

ASTRA must first prove that memory, deterministic tools, and verification solve the target tasks. Training is not a substitute for weak orchestration.

## Data lifecycle
- Record each task as a versioned trajectory: goal, context references, plan, tool name, validated arguments, tool output hash, verification result, failure category, and final human rating.
- Store provenance: source URL or local file ID, retrieval timestamp, license, author/owner where known, and content hash.
- Never collect secrets, credentials, private messages, personal sensitive data, or copyrighted material without permission.
- Keep raw data separate from curated examples. Redact secrets before any export.
- Deduplicate by normalized text hash and near-duplicate similarity.
- Split train/validation/test by source and time to reduce leakage.
- Keep a frozen golden evaluation set that is never used for training.
- Version every dataset, model, adapter, prompt, tool registry, and evaluation result.

## Training gate
Do not start LoRA until all are true:
- At least one stable local inference runtime and reproducible baseline.
- A task-specific failure analysis demonstrates a model behavior gap that retrieval/prompt/tool changes cannot fix.
- Dataset rights, consent, provenance, and redaction checks pass.
- Enough representative examples exist for train, validation, and held-out evaluation.
- Training compute, storage, and thermal limits are measured on the actual machine.
- A rollback copy of the base model and adapter metadata exists.

## LoRA experiment protocol
1. Choose one narrow task, such as structured plan generation or Hindi instruction following.
2. Freeze base model hash, tokenizer, chat template, quantization and runtime version.
3. Record baseline exact-match/schema-validity/task-success metrics.
4. Train a small adapter using PEFT; log config, seed, optimizer, learning rate, batch size, gradient accumulation, epochs, and checkpoint hashes.
5. Evaluate on the held-out set and adversarial safety cases.
6. Compare base and adapted model at equal decoding settings.
7. Reject if safety, factuality, reliability, latency, or memory regresses beyond predeclared tolerance.
8. Keep adapter separate and reversible. Merge only after separate acceptance and backup.
9. Export/convert to GGUF only after checking model-family and converter compatibility; test actual inference.

## Evaluation metrics
- Schema-valid output rate
- Tool selection precision and invalid-call rate
- End-to-end task success
- Pass^5 / success across five repeated runs for critical tasks
- Citation/provenance completeness
- Unsafe action attempts (must be zero)
- Hallucinated completion claims
- Median and p95 latency, peak RAM, tokens/second
- Recovery after process termination

## Compute reality
CPU-only inference and CPU-only training are different constraints. Quantized GGUF inference can be practical on CPU with appropriate model size, but LoRA training usually needs substantially more memory and compute. Do not promise on-device training on a phone. Use a separate optional training workstation only if the user later approves it; it does not become a runtime dependency.

## Technical references
- llama.cpp CLI: https://github.com/ggml-org/llama.cpp/tree/master/tools/cli
- Hugging Face PEFT LoRA: https://huggingface.co/docs/peft/package_reference/lora
- Hugging Face PEFT overview: https://huggingface.co/docs/transformers/peft
- SQLite WAL: https://www.sqlite.org/wal.html
- OWASP LLM Top 10, Excessive Agency: https://genai.owasp.org/
