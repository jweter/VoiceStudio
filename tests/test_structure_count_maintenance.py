import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync_structure_counts.py"
SPEC = importlib.util.spec_from_file_location("sync_structure_counts", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
maintenance = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maintenance)


@pytest.fixture
def tree(tmp_path):
    for folder in ("backend/api/routers", "backend/services"):
        directory = tmp_path / folder
        directory.mkdir(parents=True)
        (directory / "__init__.py").touch()
        (directory / "first.py").touch()
        (directory / "package").mkdir()
        (directory / "package" / "__init__.py").touch()
        (directory / "ignored.txt").touch()
    (tmp_path / "docs").mkdir()
    doc = tmp_path / "docs/STRUCTURE.md"
    doc.write_bytes(b"Architecture\r\n  1 routers, auto-included\r\n"
                    b"  1 modules of business logic\r\nOther number 42\r\n")
    return tmp_path, doc


def test_check_is_read_only_and_write_changes_only_counts(tree):
    root, doc = tree
    before = doc.read_bytes()
    assert maintenance.synchronize(root)
    assert doc.read_bytes() == before
    assert maintenance.synchronize(root, write=True)
    assert doc.read_bytes() == before.replace(b"1 routers", b"2 routers").replace(
        b"1 modules", b"2 modules")
    assert not maintenance.synchronize(root, write=True)
    assert not maintenance.synchronize(root)


@pytest.mark.parametrize("fault", ["missing_marker", "duplicate_marker", "missing_directory"])
def test_refusal_does_not_partially_update_document(tree, fault):
    root, doc = tree
    original = doc.read_bytes()
    if fault == "missing_marker":
        doc.write_bytes(original.replace(b"1 modules of business logic", b"unknown"))
    elif fault == "duplicate_marker":
        doc.write_bytes(original + b"1 modules of business logic\r\n")
    else:
        (root / "backend/services").rename(root / "backend/missing")
    before = doc.read_bytes()
    with pytest.raises(ValueError):
        maintenance.synchronize(root, write=True)
    assert doc.read_bytes() == before


def test_count_free_layout_remains_unchanged(tree):
    root, doc = tree
    before = (b"Architecture\r\n  api/routers/ routers, auto-included; HTTP\r\n"
              b"  services/ business-logic modules - TTS\r\n")
    doc.write_bytes(before)
    assert not maintenance.synchronize(root)
    assert not maintenance.synchronize(root, write=True)
    assert doc.read_bytes() == before


def test_incomplete_count_free_layout_is_refused(tree):
    root, doc = tree
    before = b"Architecture\n  api/routers/ routers, auto-included; HTTP\n"
    doc.write_bytes(before)
    with pytest.raises(ValueError):
        maintenance.synchronize(root, write=True)
    assert doc.read_bytes() == before
