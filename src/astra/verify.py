"""Deterministic verification primitives."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Verification:
    passed: bool
    checks: tuple[str, ...]
    failures: tuple[str, ...]

def verify_file_exists(path) -> Verification:
    from pathlib import Path
    target = Path(path)
    if target.is_file():
        return Verification(True, (f"exists:{target}",), ())
    return Verification(False, (), (f"missing:{target}",))

def verify_expected_text(actual: str, expected: list[str]) -> Verification:
    present = tuple(item for item in expected if item in actual)
    missing = tuple(f"missing expected text: {item}" for item in expected if item not in actual)
    return Verification(not missing, present, missing)
