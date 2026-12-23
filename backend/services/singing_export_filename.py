"""Safe download filename for a singing project's export."""

from __future__ import annotations

import hashlib
import re

_UNSAFE = re.compile(r"[^A-Za-z0-9_-]", re.ASCII)


def singing_export_filename(project_id: object, container_format: object) -> str:
    """Return ``voicestudio-singing-{id}.{ext}``.

    Every character of ``project_id`` other than an ASCII letter, digit, ``-``
    or ``_`` becomes ``_``; an empty or fully-empty result uses ``export``.
    ``container_format`` is stripped and lowercased; blank, over 16 characters or non-alphanumeric uses ``wav``.
    Inputs are coerced with ``str()`` first, so this never raises for them.
    """
    stem = _UNSAFE.sub("_", str(project_id)) or "export"
    extension = str(container_format).strip().lower()
    if len(extension) > 16 or not extension.isascii() or not extension.isalnum():
        extension = "wav"
    # The sanitized component is ASCII, so characters and bytes coincide.
    prefix = "voicestudio-singing-"
    budget = 255 - len(prefix) - 1 - len(extension)
    if len(stem) > budget:
        digest = hashlib.sha256(stem.encode("ascii")).hexdigest()[:16]
        stem = f"{stem[:budget - 17]}-{digest}"
    return f"{prefix}{stem}.{extension}"
