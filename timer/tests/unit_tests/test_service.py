import pytest

from constants import HEARTBEAT_TOPIC
import service


@pytest.fixture
def timer(mocker):
    settings = mocker.MagicMock(service_id="timer-test", wheather_api_key="weather-key", wheather_query="Madrid")
    mqtt_client = mocker.MagicMock()
    homeware = mocker.MagicMock()
    alert = mocker.MagicMock()
    timer_service = service.TimerService(settings, mqtt_client, homeware, alert)
    return timer_service


def test_astro_data_converts_weatherapi_times(timer, mocker, monkeypatch):
    response = mocker.MagicMock(status_code=200)
    response.json.return_value = {"astronomy": {"astro": {"sunset": "7:15 PM", "sunrise": "6:05 AM"}}}
    get = mocker.MagicMock(return_value=response)
    monkeypatch.setattr(service.requests, "get", get)

    timer._update_astro_data()

    assert timer.astro_data == {"sunrise": "6:05:00", "sunset": "19:15:00"}
    get.assert_called_once_with(
        "https://api.weatherapi.com/v1/astronomy.json?key=weather-key&q=Madrid",
        timeout=5,
    )


def test_astro_data_keeps_previous_values_after_http_error(timer, mocker, monkeypatch, caplog):
    timer.astro_data = {"sunrise": "6:05:00", "sunset": "19:15:00"}
    monkeypatch.setattr(service.requests, "get", mocker.MagicMock(return_value=mocker.MagicMock(status_code=503)))

    timer._update_astro_data()

    assert timer.astro_data == {"sunrise": "6:05:00", "sunset": "19:15:00"}
    assert "Status code: 503" in caplog.text


def test_heartbeat_publishes_only_after_ten_seconds(timer, mocker, monkeypatch):
    now = [10]
    monkeypatch.setattr(service.time, "time", lambda: now[0])
    timer.last_heartbeat_timestamp = 1

    timer._publish_heartbeat_if_due()
    timer.mqtt_client.publish.assert_not_called()

    now[0] = 12
    timer._publish_heartbeat_if_due()
    timer.mqtt_client.publish.assert_called_once_with(HEARTBEAT_TOPIC, "timer-test")
    assert timer.last_heartbeat_timestamp == 12
