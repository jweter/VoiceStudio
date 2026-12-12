"""`docs/STRUCTURE.md` must not carry hand-maintained counts of the trees it describes.

A number in a doc that no one regenerates is wrong the week after it is
written: the doc shipped "79 modules of business logic" when
`backend/services/` held 78. The same count then broke every change that
legitimately added a module, because the doc had to be edited in the same
commit. The count is derived data, so the doc no longer states it; the
directory listing is the source of truth.

Per CLAUDE.md's token-economy rule, mechanical claims belong in a
deterministic test, not in agent or reviewer effort. What is pinned here is
the claim that can still be checked mechanically: nothing in the doc re-adds a
hand-written count, and every engine adapter is named.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STRUCTURE = REPO / "docs" / "STRUCTURE.md"

# "<number> routers", "<number> modules of ...", "<number> services": counts of
# a tree that the filesystem already answers.
_HAND_COUNT = re.compile(r"\b\d+\s+(?:routers?|services?|modules?|adapters?)\b", re.IGNORECASE)


def test_structure_doc_states_no_hand_maintained_counts():
    text = STRUCTURE.read_text(encoding="utf-8")
    found = sorted({m.group(0) for m in _HAND_COUNT.finditer(text)})
    assert not found, (
        f"docs/STRUCTURE.md states hand-maintained count(s) {found}; "
        "describe the tree without a number so adding a module needs no doc edit"
    )


def test_every_engine_adapter_is_listed():
    engines = REPO / "backend" / "engines"
    actual = {p.name for p in engines.iterdir() if (p / "__init__.py").is_file()}
    text = STRUCTURE.read_text(encoding="utf-8")
    listed = text[text.index("per-engine adapters:") :][:400]
    missing = sorted(name for name in actual if name not in listed)
    assert not missing, f"docs/STRUCTURE.md does not list engine adapter(s): {missing}"
