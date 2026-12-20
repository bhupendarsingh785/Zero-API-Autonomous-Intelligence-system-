"""Transactional, recoverable runtime evolution.

The replaceable runtime is versioned as immutable directories. A small launcher/recovery
process reads CURRENT; candidate code is never activated until validation succeeds.
No model-produced shell strings are executed: validation commands are trusted argv arrays.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json, os, shutil, subprocess, tempfile, time
from typing import Callable, Sequence

class EvolutionError(RuntimeError):
    """A candidate could not be safely staged, validated, or activated."""

@dataclass(frozen=True)
class UpgradeResult:
    version: str
    previous_version: str | None
    activated: bool
    checks: tuple[str, ...]

class RuntimeEvolution:
    """Manage immutable releases under one dedicated runtime directory.

    Layout: releases/<version>, snapshots/<version>, CURRENT, events.jsonl.
    Keep this manager in a separately installed recovery supervisor.
    """
    def __init__(self, root: Path, *, max_release_bytes: int = 100_000_000,
                 max_validation_seconds: int = 180, max_repair_attempts: int = 2):
        self.root = Path(root).expanduser().resolve()
        self.releases, self.snapshots = self.root / "releases", self.root / "snapshots"
        self.current_file, self.events_file = self.root / "CURRENT", self.root / "events.jsonl"
        self.max_release_bytes = max_release_bytes
        self.max_validation_seconds = max_validation_seconds
        self.max_repair_attempts = max_repair_attempts
        if max_release_bytes < 1 or max_validation_seconds < 1 or max_repair_attempts < 0:
            raise ValueError("invalid evolution budgets")
        self.releases.mkdir(parents=True, exist_ok=True)
        self.snapshots.mkdir(parents=True, exist_ok=True)

    def _event(self, event: str, **details):
        with self.events_file.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"time": time.time(), "event": event, **details},
                                    sort_keys=True) + "\n")

    @staticmethod
    def _version(value: str) -> str:
        allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
        if not isinstance(value, str) or not value or len(value) > 80 or any(c not in allowed for c in value):
            raise EvolutionError("version must be a safe identifier of at most 80 characters")
        if value in {".", ".."}:
            raise EvolutionError("invalid version")
        return value

    def current_version(self) -> str | None:
        if not self.current_file.is_file():
            return None
        return self._version(self.current_file.read_text(encoding="utf-8").strip())

    def _release_size(self, root: Path) -> int:
        total = 0
        for path in root.rglob("*"):
            if path.is_symlink():
                raise EvolutionError("runtime releases may not contain symlinks")
            if path.is_file():
                total += path.stat().st_size
                if total > self.max_release_bytes:
                    raise EvolutionError("candidate exceeds release size budget")
        return total

    def stage(self, source: Path, version: str) -> Path:
        version = self._version(version)
        source = Path(source).resolve()
        if not source.is_dir():
            raise EvolutionError("candidate source must be a directory")
        destination = self.releases / version
        if destination.exists():
            raise EvolutionError(f"release already exists: {version}")
        self._release_size(source)
        temporary = Path(tempfile.mkdtemp(prefix=f".{version}-", dir=self.releases))
        try:
            shutil.copytree(source, temporary, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".git"))
            self._release_size(temporary)
            os.replace(temporary, destination)
        except Exception:
            shutil.rmtree(temporary, ignore_errors=True)
            raise
        self._event("release.staged", version=version)
        return destination

    def digest(self, release: Path) -> str:
        digest = sha256()
        for path in sorted(Path(release).rglob("*")):
            if path.is_symlink():
                raise EvolutionError("symlinks are not allowed")
            if path.is_file():
                digest.update(path.relative_to(release).as_posix().encode())
                digest.update(path.read_bytes())
        return digest.hexdigest()

    def validate(self, release: Path, commands: Sequence[Sequence[str]]) -> tuple[str, ...]:
        release = Path(release).resolve()
        if release.parent != self.releases.resolve() or not release.is_dir():
            raise EvolutionError("validation target is not a staged release")
        if not commands:
            raise EvolutionError("at least one validation command is required")
        completed = []
        for index, argv in enumerate(commands):
            if not argv or any(not isinstance(part, str) or not part for part in argv):
                raise EvolutionError("commands must be non-empty argv arrays")
            started = time.monotonic()
            try:
                result = subprocess.run(list(argv), cwd=release, capture_output=True,
                    text=True, timeout=self.max_validation_seconds, check=False,
                    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            except (OSError, subprocess.TimeoutExpired) as exc:
                self._event("validation.failed", command=index, error=type(exc).__name__)
                raise EvolutionError(f"validation command {index} could not complete") from exc
            if result.returncode:
                self._event("validation.failed", command=index, returncode=result.returncode,
                            stderr=result.stderr[-4000:])
                raise EvolutionError(f"validation command {index} failed with exit {result.returncode}")
            completed.append(f"command:{index}:passed:{time.monotonic()-started:.3f}s")
        self._event("validation.passed", checks=completed)
        return tuple(completed)

    def activate(self, version: str, *, health_check: Callable[[Path], bool],
                 validation_commands: Sequence[Sequence[str]]) -> UpgradeResult:
        version = self._version(version)
        candidate = self.releases / version
        if not candidate.is_dir():
            raise EvolutionError(f"staged release not found: {version}")
        previous = self.current_version()
        if previous == version:
            raise EvolutionError("release is already active")
        checks = self.validate(candidate, validation_commands)
        if previous:
            old, snapshot = self.releases / previous, self.snapshots / previous
            if not old.is_dir():
                raise EvolutionError("current release is missing; refusing upgrade")
            if not snapshot.exists():
                shutil.copytree(old, snapshot)
        pointer_tmp = self.root / ".CURRENT.tmp"
        pointer_tmp.write_text(version + "\n", encoding="utf-8")
        os.replace(pointer_tmp, self.current_file)
        self._event("release.activated", version=version, previous=previous,
                    digest=self.digest(candidate))
        try:
            if not health_check(candidate):
                raise EvolutionError("candidate health check failed")
        except Exception as exc:
            if previous:
                rollback_tmp = self.root / ".CURRENT.rollback"
                rollback_tmp.write_text(previous + "\n", encoding="utf-8")
                os.replace(rollback_tmp, self.current_file)
            else:
                self.current_file.unlink(missing_ok=True)
            self._event("release.rolled_back", failed_version=version, restored=previous,
                        error=type(exc).__name__)
            raise EvolutionError("health check failed; previous runtime restored") from exc
        self._event("release.healthy", version=version)
        return UpgradeResult(version, previous, True, checks)

    def rollback(self) -> str:
        current = self.current_version()
        if current is None:
            raise EvolutionError("there is no active runtime")
        snapshot = self.snapshots / current
        if not snapshot.is_dir():
            raise EvolutionError(f"no known-good snapshot exists for {current}")
        restored = f"{current}-recovered"
        target = self.releases / restored
        if target.exists():
            raise EvolutionError(f"recovery release already exists: {restored}")
        shutil.copytree(snapshot, target)
        pointer_tmp = self.root / ".CURRENT.rollback"
        pointer_tmp.write_text(restored + "\n", encoding="utf-8")
        os.replace(pointer_tmp, self.current_file)
        self._event("manual.rollback", failed_version=current, restored=restored)
        return restored
