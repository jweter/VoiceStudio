"""Check legacy structure counts or accept the explicit count-free layout.

No backend imports, network, or changes to the documented architecture.
The default is read-only; --write changes only legacy numeric spans.
The current count-free layout is validated and never rewritten.
Run inside the authorized candidate checkout before native preflight.
"""
from __future__ import annotations

import argparse
import os
import re
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTS = (
    (Path("backend/api/routers"), rb"(\d+) routers, auto-included"),
    (Path("backend/services"), rb"(\d+) modules of business logic"),
)


def module_count(directory: Path) -> int:
    if not directory.is_dir():
        raise ValueError(f"Missing module directory: {directory}")
    names = {p.stem for p in directory.glob("*.py") if p.stem != "__init__"}
    names |= {p.name for p in directory.iterdir() if (p / "__init__.py").is_file()}
    return len(names)


def updated_counts(root: Path, original: bytes) -> bytes:
    """Calculate both edits before writing anything; ambiguous markers fail."""
    original.decode("utf-8")
    # Current layout intentionally has no numeric markers. Accept only the
    # explicit replacement of BOTH lines, not accidental missing markers.
    count_free = (
        rb"(?m)^.*api/routers/\s+routers, auto-included;",
        rb"(?m)^.*services/\s+business-logic modules ",
    )
    if not any(re.search(pattern, original) for _, pattern in COUNTS):
        if all(len(re.findall(pattern, original)) == 1 for pattern in count_free):
            for relative, _ in COUNTS:
                if module_count(root / relative) < 1:
                    raise ValueError(f"Unexpected empty module directory: {relative}")
            return original
    updated = original
    for relative, pattern in COUNTS:
        matches = list(re.finditer(pattern, updated))
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one count marker for {relative}")
        match = matches[0]
        count = module_count(root / relative)
        if count < 1:
            raise ValueError(f"Unexpected empty module directory: {relative}")
        start, end = match.span(1)
        updated = updated[:start] + str(count).encode("ascii") + updated[end:]
    return updated


def synchronize(root: Path, *, write: bool = False) -> bool:
    """Return True when counts were stale. Only explicit write mutates the doc."""
    root = root.resolve()
    path = root / "docs" / "STRUCTURE.md"
    if path.resolve() != path or not path.is_file():
        raise ValueError("Expected regular in-tree docs/STRUCTURE.md")
    original = path.read_bytes()
    updated = updated_counts(root, original)
    if original == updated:
        return False
    if write:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".structure-", delete=False) as handle:
            temp = Path(handle.name)
            try:
                handle.write(updated)
                handle.flush()
                os.fsync(handle.fileno())
            except BaseException:
                handle.close()
                temp.unlink(missing_ok=True)
                raise
        try:
            os.chmod(temp, stat.S_IMODE(path.stat().st_mode))
            if path.read_bytes() != original:
                raise ValueError("Structure document changed during synchronization")
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Read-only drift check (default)")
    mode.add_argument("--write", action="store_true", help="Update legacy count spans; current layout is unchanged")
    args = parser.parse_args()
    try:
        changed = synchronize(ROOT, write=args.write)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Structure count maintenance refused: {exc}\n")
    if changed and not args.write:
        print("Structure counts are stale; run with --write in an authorized checkout.")
        return 1
    print("Structure counts updated." if changed else "Structure layout is current.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
