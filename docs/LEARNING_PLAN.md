# Learning and evaluation plan

## Distinguish the layers
- Memory: durable task facts and checkpoints in SQLite.
- Retrieval: selecting relevant stored records for a prompt.
- Workflow improvement: changing prompts, tools, and policies based on measured failures.
- Fine-tuning: changing model weights using a separately prepared dataset and training process.

## Staged plan
1. Establish a fixed evaluation set and baseline task success rate.
2. Collect reviewed, consented, non-sensitive task trajectories with provenance.
3. Deduplicate, redact secrets, split train/validation/test, and document licenses.
4. Run LoRA experiments only when suitable compute and a compatible base model are available.
5. Compare against the untouched baseline; reject adapters that regress safety or task success.

No model training is performed by this initial repository foundation.
