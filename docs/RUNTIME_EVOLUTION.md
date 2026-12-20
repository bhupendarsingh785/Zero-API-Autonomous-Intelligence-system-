# ASTRA Runtime Evolution

ASTRA can propose and apply runtime updates autonomously inside its dedicated runtime root.
This module implements immutable release staging, a release-size budget, deterministic
content digests, trusted argv-based validation, atomic active-version pointer replacement,
health-check activation, automatic rollback and a local JSONL event trail.

## Operational contract

1. The replaceable runtime lives only under the configured runtime root.
2. The recovery supervisor/launcher is installed separately and must not be imported from
   or overwritten by a candidate release.
3. Trusted application code supplies validation argv arrays (for example Python compile
   and pytest commands). Model output must never supply arbitrary shell commands.
4. A trusted health-check adapter starts the staged runtime in an isolated child process
   with explicit CPU, memory, time and filesystem limits.
5. The launcher reads CURRENT on startup. Failed health checks atomically restore the
   prior pointer.
6. Keep runtime root on a filesystem that supports atomic rename and maintain offline backup.

## Remaining platform boundary

This release manager does not itself create an OS sandbox, enforce cgroups/job-object limits,
deny network egress, or launch a child process. Those controls belong in the platform launcher
adapter and must be completed before running untrusted tools or granting access outside the
dedicated workspace. A callback returning True is not a production-isolated health check.
