"""Heater mode on ecoMAX 850C (cascade controller).

The 850C has one "Praca w LATO" (work in summer) switch per mixer circuit
(numbers 28-33) and the controller-wide summer mode "Tryb LATO" (number 145,
OFF/ON/Auto). It also has no regParamsData[2049]. Before the fix the heater
mode select picked circuit 1's switch (number 28) and was always unavailable.
"""

from unittest.mock import AsyncMock, MagicMock

from homeassistant.components.select import SelectEntityDescription
import pytest

from custom_components.econet300.api import Econet300Api
from custom_components.econet300.common import EconetDataCoordinator
from custom_components.econet300.common_functions import (
    find_heater_mode_param,
    get_heater_mode_options,
)
from custom_components.econet300.select import EconetSelect

_CIRCUIT_DESC = (
    "TAK = obieg grzewczy jest załączony gdy trwa tryb LATO. "
    "NIE = obieg grzewczy jest wyłączony gdy trwa tryb LATO"
)


def _circuit_summer_param(number: int) -> dict:
    return {
        "value": 0,
        "maxv": 1,
        "minv": 0,
        "edit": True,
        "unit": 31,
        "mult": 0,
        "offset": 2,
        "name": "Praca w LATO",
        "description": _CIRCUIT_DESC,
        "index": number,
        "number": number,
        "pass_index": 0,
        "unit_name": "",
        "enum": {"id": 2, "values": ["Nie", "Tak"], "first": 0},
        "enum_value": "Nie",
        "locked": False,
    }


def _merged_850c(summer_mode_value: int = 0) -> dict:
    params = {str(n): _circuit_summer_param(n) for n in range(28, 34)}
    params["145"] = {
        "value": summer_mode_value,
        "maxv": 2,
        "minv": 0,
        "edit": True,
        "unit": 31,
        "mult": 0,
        "offset": 11,
        "name": "Tryb LATO",
        "index": 145,
        "number": 145,
        "pass_index": 0,
        "unit_name": "",
        "enum": {"id": 11, "values": ["OFF", "ON", "Auto"], "first": 0},
        "enum_value": ["OFF", "ON", "Auto"][summer_mode_value],
        "locked": False,
    }
    params["146"] = {
        "value": 21,
        "maxv": 30,
        "minv": 5,
        "edit": True,
        "unit": 1,
        "mult": 1.0,
        "offset": 0,
        "name": "Temperatura włączenia LATO",
        "index": 146,
        "number": 146,
    }
    return {"parameters": params}


def test_find_heater_mode_param_850c_picks_global_mode():
    """The controller-wide 'Tryb LATO' (145) wins over per-circuit switches."""
    param = find_heater_mode_param(_merged_850c())
    assert param is not None
    assert param["number"] == 145
    assert get_heater_mode_options(param) == ["OFF", "ON", "Auto"]


def test_find_heater_mode_param_never_picks_circuit_switch():
    """With only per-circuit switches present, no heater mode is resolved."""
    merged = _merged_850c()
    del merged["parameters"]["145"]
    del merged["parameters"]["146"]
    assert find_heater_mode_param(merged) is None


def _build_entity(merged: dict) -> tuple[EconetSelect, MagicMock]:
    coordinator = MagicMock(spec=EconetDataCoordinator)
    coordinator.data = {
        "sysParams": {"controllerID": "ecoMAX 850C"},
        "regParams": {},
        "paramsEdits": {},
        "regParamsData": {"0": 1},  # no "2049" on 850C
        "mergedData": merged,
    }
    coordinator.single_device_tree = False
    coordinator.last_update_success = True

    api = MagicMock(spec=Econet300Api)
    api.uid = "test-uid"
    api.set_param = AsyncMock(return_value=True)
    api.set_param_by_index = AsyncMock(return_value=True)

    description = SelectEntityDescription(
        key="heater_mode", name="Heater Mode", translation_key="heater_mode"
    )
    entity = EconetSelect(
        description, coordinator, api, "heaterMode", find_heater_mode_param(merged)
    )
    entity.async_write_ha_state = MagicMock()  # type: ignore[method-assign]
    return entity, api


@pytest.mark.parametrize(("value", "option"), [(0, "OFF"), (1, "ON"), (2, "Auto")])
def test_850c_state_from_merged_value_without_2049(value, option):
    """Without regParamsData[2049] the state comes from the merged param value."""
    entity, _ = _build_entity(_merged_850c(value))
    entity._refresh_from_reg_params()  # noqa: SLF001
    assert entity._attr_available is True  # noqa: SLF001
    assert entity.current_option == option


@pytest.mark.asyncio
async def test_850c_write_targets_global_mode():
    """Writing goes to number 145, never to a circuit switch (28-33)."""
    entity, api = _build_entity(_merged_850c(0))
    await entity.async_select_option("Auto")
    api.set_param.assert_not_called()
    api.set_param_by_index.assert_awaited_once_with(145, 2)
