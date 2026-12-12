"""Tests for backend/services/singing_render_cap_status.py."""
import pytest

from services.singing_render_cap_status import full_render_cap_usage_status


@pytest.mark.parametrize("percent", [0.0, 50.0, 89.9])
def test_under_ninety_is_within_limit(percent):
    assert full_render_cap_usage_status(percent) == "within_limit"


@pytest.mark.parametrize("percent", [90.0, 95.0, 99.9])
def test_ninety_to_under_hundred_is_near_limit(percent):
    assert full_render_cap_usage_status(percent) == "near_limit"


@pytest.mark.parametrize("percent", [100.0, 150.0])
def test_hundred_or_more_is_at_limit(percent):
    assert full_render_cap_usage_status(percent) == "at_limit"


@pytest.mark.parametrize("percent", [-1.0, -500.0])
def test_negative_is_treated_as_zero(percent):
    assert full_render_cap_usage_status(percent) == "within_limit"


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf"), None, "abc", [], object()])
def test_unmeasurable_input_is_within_limit_without_raising(value):
    assert full_render_cap_usage_status(value) == "within_limit"
