"""Regression tests for the wheel positions reported by Pandora."""

import pytest

from pandora_cas.data import CurrentState


@pytest.mark.parametrize("transport", ["http", "websocket"])
def test_tpms_wheel_positions(transport):
    # Use distinct pressures to catch swaps between axles as well as sides.
    # The API spells the front wheel keys "forvard" in both payload formats.
    readings = {
        "CAN_TMPS_forvard_left": 2.1,
        "CAN_TMPS_forvard_right": 2.2,
        "CAN_TMPS_back_left": 2.3,
        "CAN_TMPS_back_right": 2.4,
        "CAN_TMPS_reserve": 2.5,
    }
    if transport == "http":
        args = CurrentState.get_http_state_args({"can": readings}, identifier=1)
    else:
        args = CurrentState.get_ws_state_args(readings, identifier=1)

    state = CurrentState(**args)
    assert state.can_tpms_front_left == 2.1
    assert state.can_tpms_front_right == 2.2
    assert state.can_tpms_back_left == 2.3
    assert state.can_tpms_back_right == 2.4
    assert state.can_tpms_reserve == 2.5


def test_single_wheel_update_preserves_other_positions():
    # A partial push must not update the opposite axle or clear other tires.
    assert CurrentState.get_ws_state_args({"CAN_TMPS_forvard_right": 1.8}) == {
        "can_tpms_front_right": 1.8
    }
