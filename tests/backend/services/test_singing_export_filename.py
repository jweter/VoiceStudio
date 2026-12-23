"""Tests for backend/services/singing_export_filename.py."""
import pytest

from services.singing_export_filename import singing_export_filename


def test_safe_id_is_preserved_and_extension_lowercased():
    assert singing_export_filename("abc123_-X", "WAV") == "voicestudio-singing-abc123_-X.wav"


def test_unsafe_characters_are_each_replaced():
    assert singing_export_filename("proj:a/b", "mp3") == "voicestudio-singing-proj_a_b.mp3"
    assert singing_export_filename("a b..c", "flac") == "voicestudio-singing-a_b__c.flac"


def test_non_ascii_letters_are_unsafe():
    assert singing_export_filename("caf\u00e9", "wav") == "voicestudio-singing-caf_.wav"


@pytest.mark.parametrize("project_id", ["", None])
def test_empty_id_uses_export(project_id):
    expected = "voicestudio-singing-None.flac" if project_id is None else "voicestudio-singing-export.flac"
    assert singing_export_filename(project_id, "flac") == expected


def test_format_is_stripped_and_lowercased():
    assert singing_export_filename("abc", "  FLAC  ") == "voicestudio-singing-abc.flac"


@pytest.mark.parametrize("container_format", ["", "   "])
def test_blank_format_uses_wav(container_format):
    assert singing_export_filename("abc", container_format) == "voicestudio-singing-abc.wav"


def test_never_raises_on_odd_input():
    assert singing_export_filename(123, 456) == "voicestudio-singing-123.456"


@pytest.mark.parametrize("fmt", ["../mp3", "a\\b", "wav\r\nX: y", "x.exe", "ｍp3"])
def test_unsafe_extension_cannot_escape_filename(fmt):
    assert singing_export_filename("abc", fmt) == "voicestudio-singing-abc.wav"

@pytest.mark.parametrize("extension", ["flac", "x" * 256])
def test_long_exports_fit_one_component_and_remain_distinct(extension):
    names = [singing_export_filename("a" * 300 + suffix, extension) for suffix in "12"]
    assert len(set(names)) == 2
    for name in names:
        assert len(name.encode("ascii")) <= 255
        assert name.endswith(".flac" if extension == "flac" else ".wav")
