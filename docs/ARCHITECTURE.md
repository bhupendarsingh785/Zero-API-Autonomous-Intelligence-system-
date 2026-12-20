# Architecture

## Runtime boundary
The Python process is the orchestrator. Agent roles are ordinary Python objects; they do not run as network services. A single adapter invokes the local inference executable using a bounded subprocess call.

## Task lifecycle
1. Accept a user goal.
2. Create a durable SQLite task record.
3. Plan and execute only registered tools.
4. Require explicit approval for non-allowlisted or destructive actions.
5. Verify outputs before marking a task complete.
6. Persist state transitions and audit events.

## Model boundary
The first adapter targets llama.cpp's command-line executable and GGUF files. ASTRA must not start or call llama-server, localhost HTTP endpoints, or hosted inference providers.

## Current scope
This commit provides a minimal foundation. It does not yet implement a complete planner loop, filesystem sandbox, browser research, model download, fine-tuning, or autonomous self-modification.
