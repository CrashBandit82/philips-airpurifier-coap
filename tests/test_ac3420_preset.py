"""AC3420: the preset is read back while the humidifier owns NEW2_MODE_C."""

from types import SimpleNamespace

import pytest

from custom_components.philips_airpurifier_coap.const import PhilipsApi
from custom_components.philips_airpurifier_coap.philips import PhilipsAC3420


def _fan(status: dict) -> PhilipsAC3420:
    fan = object.__new__(PhilipsAC3420)
    fan.coordinator = SimpleNamespace(status=status)
    fan._collect_available_preset_modes()
    return fan


@pytest.mark.parametrize(
    ("mode_b", "expected"),
    [(0, "auto"), (17, "sleep"), (18, "turbo"), (19, "medium")],
)
@pytest.mark.parametrize("mode_c", [1, 2, 3, 18, 25])
def test_preset_ignores_mode_c(mode_b: int, mode_c: int, expected: str) -> None:
    """Whatever the humidifier sets in NEW2_MODE_C, the preset follows NEW2_MODE_B."""
    fan = _fan({PhilipsApi.NEW2_POWER: 1, PhilipsApi.NEW2_MODE_B: mode_b, PhilipsApi.NEW2_MODE_C: mode_c})
    assert fan.preset_mode == expected


def test_no_preset_when_off_or_manual_speed() -> None:
    """Off, or a manual speed (NEW2_MODE_B 1-5), is no preset."""
    assert _fan({PhilipsApi.NEW2_POWER: 0, PhilipsApi.NEW2_MODE_B: 0, PhilipsApi.NEW2_MODE_C: 3}).preset_mode is None
    assert _fan({PhilipsApi.NEW2_POWER: 1, PhilipsApi.NEW2_MODE_B: 2, PhilipsApi.NEW2_MODE_C: 2}).preset_mode is None


def _speed_fan(status: dict) -> PhilipsAC3420:
    fan = _fan(status)
    fan._speeds = []
    fan._available_speeds = {}
    fan._collect_available_speeds()
    return fan


@pytest.mark.parametrize(("mode_b", "expected"), [(1, 20), (2, 40), (3, 60), (4, 80), (5, 100)])
@pytest.mark.parametrize("mode_c", [1, 2, 3, 18])
def test_percentage_ignores_mode_c(mode_b: int, mode_c: int, expected: int) -> None:
    """Measured on an AC3420/10: NEW2_MODE_C is the running speed, the manual speed is NEW2_MODE_B."""
    fan = _speed_fan({PhilipsApi.NEW2_POWER: 1, PhilipsApi.NEW2_MODE_B: mode_b, PhilipsApi.NEW2_MODE_C: mode_c})
    assert fan.percentage == expected


def test_no_percentage_in_preset() -> None:
    """Auto (NEW2_MODE_B 0) running at speed 2 is no manual speed."""
    fan = _speed_fan({PhilipsApi.NEW2_POWER: 1, PhilipsApi.NEW2_MODE_B: 0, PhilipsApi.NEW2_MODE_C: 2})
    assert fan.percentage is None
