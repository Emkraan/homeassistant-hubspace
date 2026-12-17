"""A fan that advertises ``power / fan-power`` must be turned off with that instance."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.hubspace.aioafero.device import AferoDevice, AferoState
from custom_components.hubspace.aioafero.v1.controllers.fan import FanController

SPEEDS = [{"name": f"fan-speed-5-{n:03d}"} for n in (0, 20, 40, 60, 80, 100)]


def _state(cls: str, inst: str | None, value) -> AferoState:
    return AferoState(functionClass=cls, functionInstance=inst, value=value)


def _device(power_instance: str | None) -> AferoDevice:
    return AferoDevice(
        id="fan-1",
        device_id="fan-1",
        model="5-speed",
        device_class="ceiling-fan",
        default_name="Fan",
        default_image="fan",
        friendly_name="Ceiling Fan",
        functions=[
            {
                "functionClass": "fan-speed",
                "functionInstance": "fan-speed",
                "values": SPEEDS,
            }
        ],
        states=[
            _state("power", power_instance, "on"),
            _state("fan-speed", "fan-speed", "fan-speed-5-060"),
            _state("available", None, True),
        ],
        children=[],
        manufacturerName="Home Decorators",
    )


async def _controller(power_instance: str | None) -> tuple[FanController, AsyncMock]:
    controller = FanController(MagicMock())
    await controller.initialize_elem(_device(power_instance))
    update = AsyncMock()
    controller.update = update
    return controller, update


@pytest.mark.parametrize("power_instance", ["fan-power", None])
async def test_off_keeps_the_advertised_power_instance(power_instance):
    controller, update = await _controller(power_instance)
    await controller.turn_off("fan-1")
    obj = update.await_args.kwargs["obj_in"]
    assert obj.on.api_value["value"] == "off"
    assert obj.on.api_value["functionInstance"] == power_instance


async def test_speed_zero_turns_off_with_the_advertised_instance():
    controller, update = await _controller("fan-power")
    await controller.set_speed("fan-1", 0)
    obj = update.await_args.kwargs["obj_in"]
    assert obj.on.api_value == {
        "value": "off",
        "functionClass": "power",
        "functionInstance": "fan-power",
    }


async def test_turn_on_keeps_the_advertised_power_instance():
    controller, update = await _controller("fan-power")
    await controller.turn_on("fan-1")
    obj = update.await_args.kwargs["obj_in"]
    assert obj.on.api_value["functionInstance"] == "fan-power"
