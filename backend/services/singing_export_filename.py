"""Safe download filename for a singing project's export."""

from __future__ import annotations

import re

_UNSAFE = re.compile(r"[^A-Za-z0-9_-]", re.ASCII)


def singing_export_filename(project_id: object, container_format: object) -> str:
    """Return ``voicestudio-singing-{id}.{ext}``.

    Every character of ``project_id`` other than an ASCII letter, digit, ``-``
    or ``_`` becomes ``_``; an empty or fully-empty result uses ``export``.
    ``container_format`` is stripped and lowercased; blank or non-alphanumeric uses ``wav``.
    Inputs are coerced with ``str()`` first, so this never raises for them.
    """
    stem = _UNSAFE.sub("_", str(project_id)) or "export"
    extension = str(container_format).strip().lower()
    if not extension.isascii() or not extension.isalnum():
        extension = "wav"
    return f"voicestudio-singing-{stem}.{extension}"
