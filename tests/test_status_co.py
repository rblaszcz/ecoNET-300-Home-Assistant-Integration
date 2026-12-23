"""statusCO is a raw status code, not a value of the ecoNET Mode{} table."""

import json
from pathlib import Path

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import EntityCategory
import pytest

from custom_components.econet300.const import (
    ENTITY_VALUE_PROCESSOR,
    SENSOR_ENUM_OPTIONS,
)
from custom_components.econet300.const.entity_maps.categories import ENTITY_CATEGORY
from custom_components.econet300.const.entity_maps.device_classes import (
    ENTITY_SENSOR_DEVICE_CLASS_MAP,
)

FIXTURES = Path(__file__).parent / "fixtures"


def _curr(controller: str, name: str = "regParams.json") -> dict:
    data = json.loads((FIXTURES / controller / name).read_text(encoding="utf-8"))
    return data.get("curr", data)


@pytest.mark.parametrize(
    ("fixture", "mode", "status_co"),
    [
        # ecoMAX860P3-C: boiler working -> 0, paused / turned off -> 2.
        ("regParams_operation.json", 3, 0),
        ("regParams_paused.json", 5, 2),
        ("regParams_off.json", 0, 2),
    ],
)
def test_ecomax860p3_c_status_co_is_not_mode(fixture, mode, status_co):
    """Decoding statusCO with Mode{} showed 'fire_up' for a switched-off boiler."""
    curr = _curr("ecoMAX860P3-C", fixture)
    assert curr["mode"] == mode
    assert curr["statusCO"] == status_co
    assert ENTITY_VALUE_PROCESSOR["statusCO"](curr["statusCO"]) == status_co
    assert ENTITY_VALUE_PROCESSOR["mode"](curr["mode"]) != "fire_up"


@pytest.mark.parametrize("raw", [0, 1, 2, 10, 16, 32, 40])
def test_status_co_values_seen_in_fixtures_are_kept_raw(raw):
    """Values outside Mode{} (10, 16, 32, 40) and inside it are both kept as codes."""
    assert ENTITY_VALUE_PROCESSOR["statusCO"](raw) == raw


@pytest.mark.parametrize("raw", [None, True, "", "n/a"])
def test_status_co_invalid_values(raw):
    """Missing or non-numeric values give no state."""
    assert ENTITY_VALUE_PROCESSOR["statusCO"](raw) is None


def test_status_co_entity_description():
    """StatusCO is a diagnostic sensor without enum options."""
    assert ENTITY_SENSOR_DEVICE_CLASS_MAP.get("statusCO") != SensorDeviceClass.ENUM
    assert "statusCO" not in SENSOR_ENUM_OPTIONS
    assert ENTITY_CATEGORY.get("statusCO") == EntityCategory.DIAGNOSTIC
