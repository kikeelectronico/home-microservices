import pytest
import requests

import homeware


@pytest.fixture
def client():
    return homeware.Homeware("http://homeware.local", "secret")


def test_get_returns_json_and_sets_auth(client, mocker, monkeypatch):
    response = mocker.MagicMock(status_code=200)
    response.json.return_value = {"Modo": "Manual"}
    get = mocker.MagicMock(return_value=response)
    monkeypatch.setattr(homeware.requests, "get", get)

    assert client.get("air-1", "currentModeSettings") == {"Modo": "Manual"}
    get.assert_called_once_with(
        "http://homeware.local/api/devices/air-1/states/currentModeSettings",
        headers={"Authorization": "bearer secret"},
        timeout=homeware.REQUEST_TIMEOUT,
    )


def test_get_returns_none_on_non_200_status(client, mocker, monkeypatch, caplog):
    response = mocker.MagicMock(status_code=404)
    monkeypatch.setattr(homeware.requests, "get", mocker.MagicMock(return_value=response))

    assert client.get("air-1", "currentModeSettings") is None
    assert "404" in caplog.text


@pytest.mark.parametrize("failure", [requests.Timeout("slow"), requests.ConnectionError("down")])
def test_get_returns_none_on_network_error(client, failure, mocker, monkeypatch, caplog):
    monkeypatch.setattr(homeware.requests, "get", mocker.MagicMock(side_effect=failure))

    assert client.get("air-1", "currentModeSettings") is None
    assert "Fail to get Homeware status" in caplog.text


def test_get_returns_none_on_invalid_json(client, mocker, monkeypatch, caplog):
    response = mocker.MagicMock(status_code=200)
    response.json.side_effect = ValueError("not json")
    monkeypatch.setattr(homeware.requests, "get", mocker.MagicMock(return_value=response))

    assert client.get("air-1", "currentModeSettings") is None
    assert "not json" in caplog.text