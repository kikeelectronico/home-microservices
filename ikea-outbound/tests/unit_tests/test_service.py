import json
import logging

import pytest

import service


@pytest.fixture
def outbound_service(mocker):
    return service.IkeaOutboundService(mocker.MagicMock(), mocker.MagicMock())


def calls(outbound_service):
    return [
        (call.args[1], call.args[2])
        for call in outbound_service.ikea.updateDeviceAttribute.call_args_list
    ]


def test_message_dispatches_on_state(outbound_service):
    outbound_service._handle_message("device/outlet-1/on", json.dumps(True))

    outbound_service.ikea.updateDeviceAttribute.assert_called_once_with("outlet-1", "isOn", True)


def test_message_unwraps_payload_with_param_key(outbound_service):
    outbound_service._handle_message("device/outlet-1/on", json.dumps({"on": False}))

    outbound_service.ikea.updateDeviceAttribute.assert_called_once_with("outlet-1", "isOn", False)


def test_message_dispatches_mode_and_completes_speed_from_homeware(outbound_service):
    outbound_service.homeware.get.return_value = "Media"

    outbound_service._handle_message(
        "device/air-1/currentModeSettings", json.dumps({"Modo": "Manual"})
    )

    outbound_service.homeware.get.assert_called_once_with("air-1", "currentFanSpeedSetting")
    assert calls(outbound_service) == [("fanMode", "on"), ("motorState", 30), ("fanMode", "on")]


def test_message_accepts_unquoted_speed_and_completes_mode_from_homeware(outbound_service):
    outbound_service.homeware.get.return_value = {"Modo": "Manual"}

    outbound_service._handle_message("device/air-1/currentFanSpeedSetting", b"Alta")

    outbound_service.homeware.get.assert_called_once_with("air-1", "currentModeSettings")
    assert calls(outbound_service) == [("fanMode", "on"), ("motorState", 50), ("fanMode", "on")]


@pytest.mark.parametrize("payload", ["not-json", None, "[]", '"text"', "null"])
def test_message_logs_and_ignores_invalid_payloads(outbound_service, payload, caplog):
    outbound_service._handle_message("device/outlet-1/on", payload)

    assert caplog.records
    assert all(record.levelname == "WARNING" for record in caplog.records)
    outbound_service.ikea.updateDeviceAttribute.assert_not_called()


def test_message_ignores_topic_without_three_parts(outbound_service, caplog):
    outbound_service._handle_message("device/outlet-1", json.dumps({"on": True}))

    assert "Unexpected topic" in caplog.text
    outbound_service.ikea.updateDeviceAttribute.assert_not_called()


def test_message_ignores_param_without_handler(outbound_service):
    outbound_service._handle_message("device/outlet-1/voltage", json.dumps(238.2))

    outbound_service.ikea.updateDeviceAttribute.assert_not_called()
    outbound_service.homeware.get.assert_not_called()


def test_message_logs_handler_errors_instead_of_raising(outbound_service, caplog):
    outbound_service.ikea.updateDeviceAttribute.side_effect = RuntimeError("boom")

    outbound_service._handle_message("device/outlet-1/on", json.dumps(True))

    assert any(record.levelno == logging.ERROR for record in caplog.records)
    assert "Error handling device/outlet-1/on" in caplog.text


def test_run_waits_until_shutdown_requested(outbound_service, mocker, monkeypatch):
    stop_requested = mocker.MagicMock(side_effect=[False, False, True])
    wait_for_stop = mocker.MagicMock()
    monkeypatch.setattr(service, "stop_requested", stop_requested)
    monkeypatch.setattr(service, "wait_for_stop", wait_for_stop)

    outbound_service.run()

    assert wait_for_stop.call_count == 2
    wait_for_stop.assert_called_with(1)