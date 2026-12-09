import pytest

import state_handlers


def calls(ikea):
    return [(call.args[1], call.args[2]) for call in ikea.updateDeviceAttribute.call_args_list]


@pytest.mark.parametrize(
    ("mode", "expected"),
    [("Apagado", [("fanMode", "off")]), ("Automático", [("fanMode", "auto")])],
)
def test_air_purifier_translates_non_manual_modes(mode, expected, mocker):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()
    homeware.get.return_value = "Media"  # velocidad que no llega en el mensaje

    state_handlers.air_purifier(ikea, homeware, "air-1", {"currentModeSettings": {"Modo": mode}})

    assert calls(ikea) == expected


@pytest.mark.parametrize(("speed", "motor_state"), [("Baja", 10), ("Media", 30), ("Alta", 50)])
def test_air_purifier_translates_manual_fan_speed(speed, motor_state, mocker):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()

    state_handlers.air_purifier(
        ikea,
        homeware,
        "air-1",
        {"currentModeSettings": {"Modo": "Manual"}, "currentFanSpeedSetting": speed},
    )

    assert calls(ikea) == [
        ("fanMode", "on"),
        ("motorState", motor_state),
        ("fanMode", "on"),
    ]
    homeware.get.assert_not_called()  # el estado ya estaba completo


def test_air_purifier_completes_missing_speed_from_homeware(mocker):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()
    homeware.get.return_value = "Alta"

    state_handlers.air_purifier(ikea, homeware, "air-1", {"currentModeSettings": {"Modo": "Manual"}})

    homeware.get.assert_called_once_with("air-1", "currentFanSpeedSetting")
    assert calls(ikea) == [("fanMode", "on"), ("motorState", 50), ("fanMode", "on")]


def test_air_purifier_completes_missing_mode_from_homeware(mocker):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()
    homeware.get.return_value = {"Modo": "Manual"}

    state_handlers.air_purifier(ikea, homeware, "air-1", {"currentFanSpeedSetting": "Baja"})

    homeware.get.assert_called_once_with("air-1", "currentModeSettings")
    assert calls(ikea) == [("fanMode", "on"), ("motorState", 10), ("fanMode", "on")]


def test_air_purifier_skips_when_homeware_cannot_complete(mocker, caplog):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()
    homeware.get.return_value = None

    state_handlers.air_purifier(ikea, homeware, "air-1", {"currentModeSettings": {"Modo": "Manual"}})

    ikea.updateDeviceAttribute.assert_not_called()
    assert "Cannot complete 'currentFanSpeedSetting'" in caplog.text


@pytest.mark.parametrize("mode_settings", [None, {}])
def test_air_purifier_ignores_invalid_mode(mode_settings, mocker, caplog):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()
    state = {"currentModeSettings": mode_settings, "currentFanSpeedSetting": "Baja"}

    state_handlers.air_purifier(ikea, homeware, "air-1", state)

    ikea.updateDeviceAttribute.assert_not_called()
    assert caplog.records
    assert all(record.levelname == "WARNING" for record in caplog.records)


@pytest.mark.parametrize("value", [True, False])
def test_on_updates_ikea_boolean_attribute(value, mocker):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()

    state_handlers.on(ikea, homeware, "outlet-1", {"on": value})

    ikea.updateDeviceAttribute.assert_called_once_with("outlet-1", "isOn", value)
    homeware.get.assert_not_called()


@pytest.mark.parametrize("value", [None, "on", 1])
def test_on_ignores_non_boolean_state(value, mocker, caplog):
    ikea, homeware = mocker.MagicMock(), mocker.MagicMock()

    state_handlers.on(ikea, homeware, "outlet-1", {"on": value})

    ikea.updateDeviceAttribute.assert_not_called()
    assert "Invalid 'on' value" in caplog.text