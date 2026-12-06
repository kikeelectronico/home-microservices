import json
from datetime import datetime, timezone

import pytest

from constants import (
    CALENDAR_INTERVAL,
    EVENT_ENDED_TOPIC,
    EVENT_STARTED_TOPIC,
    TASK_TOPIC,
    TODAY_REQUEST_TOPIC,
    TODAY_TOPIC,
)
import service


@pytest.fixture
def calendar_service(mocker):
    calendar_api = mocker.MagicMock()
    instance = service.CalendarInflowService(["calendar-1"], calendar_api)
    instance.initialize(mocker.MagicMock())
    return instance


def test_update_if_due_fetches_calendar_and_updates_timestamp(calendar_service, mocker, monkeypatch):
    calendar_service.calendar_api.get_upcoming_events.return_value = []
    now = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)
    datetime_mock = mocker.MagicMock(wraps=datetime)
    datetime_mock.now.return_value = now
    monkeypatch.setattr(service, "datetime", datetime_mock)
    monkeypatch.setattr(service.time, "time", lambda: CALENDAR_INTERVAL + 1)

    calendar_service.update_if_due()

    calendar_service.calendar_api.get_upcoming_events.assert_called_once_with(["calendar-1"], now)
    assert calendar_service.last_poll_timestamp == CALENDAR_INTERVAL + 1
    calendar_service.mqtt_client.publish.assert_called_once_with(
        TODAY_TOPIC,
        json.dumps({"date": "2026-06-03", "events": []}),
        qos=1,
        retain=True,
    )


def test_update_if_due_skips_calendar_before_interval(calendar_service, monkeypatch):
    monkeypatch.setattr(service.time, "time", lambda: CALENDAR_INTERVAL - 1)

    calendar_service.update_if_due()

    calendar_service.calendar_api.get_upcoming_events.assert_not_called()
    calendar_service.mqtt_client.publish.assert_not_called()


def test_refresh_publishes_daily_summary_and_start_and_end_tasks(calendar_service, mocker, monkeypatch):
    now = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)
    event = {
        "id": "event-1",
        "summary": "Saving session",
        "calendarId": "calendar-1",
        "calendarName": "Personal",
        "start": {"dateTime": "2026-06-03T12:00:00+02:00"},
        "end": {"dateTime": "2026-06-03T13:00:00+02:00"},
    }
    calendar_service.calendar_api.get_upcoming_events.return_value = [event]
    datetime_mock = mocker.MagicMock(wraps=datetime)
    datetime_mock.now.return_value = now
    monkeypatch.setattr(service, "datetime", datetime_mock)
    monkeypatch.setattr(service.time, "time", lambda: 100)

    calendar_service._refresh()

    calls = [call.args for call in calendar_service.mqtt_client.publish.call_args_list]
    assert calls[0] == (
        TODAY_TOPIC,
        json.dumps({
            "date": "2026-06-03",
            "events": [{
                "id": "event-1",
                "name": "Saving session",
                "calendar_id": "calendar-1",
                "calendar_name": "Personal",
                "start": datetime.fromisoformat(event["start"]["dateTime"]).astimezone().isoformat(),
                "end": datetime.fromisoformat(event["end"]["dateTime"]).astimezone().isoformat(),
                "all_day": False,
            }],
        }),
    )
    assert calendar_service.mqtt_client.publish.call_args_list[0].kwargs == {"qos": 1, "retain": True}

    start_task_id = "calendar:calendar-1:event-1:2026-06-03T12:00:00+02:00"
    end_task_id = f"{start_task_id}:end"
    start_payload = {
        "id": "event-1",
        "name": "Saving session",
        "calendar_id": "calendar-1",
        "calendar_name": "Personal",
        "start": event["start"]["dateTime"],
        "end": event["end"]["dateTime"],
    }
    assert [json.loads(call[1]) for call in calls[1:]] == [
        {"action": "delete", "id": start_task_id},
        {
            "action": "set",
            "id": start_task_id,
            "time": datetime.fromisoformat(event["start"]["dateTime"]).timestamp(),
            "asserts": [],
            "target": {"topic": EVENT_STARTED_TOPIC, "payload": start_payload},
        },
        {"action": "delete", "id": end_task_id},
        {
            "action": "set",
            "id": end_task_id,
            "time": datetime.fromisoformat(event["end"]["dateTime"]).timestamp(),
            "asserts": [],
            "target": {"topic": EVENT_ENDED_TOPIC, "payload": start_payload},
        },
    ]
    assert all(call[0] == TASK_TOPIC for call in calls[1:])
    assert calendar_service.scheduled_task_ids == {start_task_id, end_task_id}


def test_refresh_includes_all_day_events_in_summary_but_does_not_schedule_them(calendar_service, mocker, monkeypatch):
    now = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)
    event = {
        "id": "event-1",
        "summary": "Holiday",
        "calendarId": "calendar-1",
        "calendarName": "Personal",
        "start": {"date": "2026-06-03"},
        "end": {"date": "2026-06-04"},
    }
    calendar_service.calendar_api.get_upcoming_events.return_value = [event]
    datetime_mock = mocker.MagicMock(wraps=datetime)
    datetime_mock.now.return_value = now
    monkeypatch.setattr(service, "datetime", datetime_mock)
    monkeypatch.setattr(service.time, "time", lambda: 100)

    calendar_service._refresh()

    payload = json.loads(calendar_service.mqtt_client.publish.call_args.args[1])
    assert payload["events"][0]["all_day"] is True
    assert payload["events"][0]["start"] == "2026-06-03"
    assert payload["events"][0]["end"] == "2026-06-04"
    assert calendar_service.mqtt_client.publish.call_count == 1
    assert calendar_service.scheduled_task_ids == set()


def test_refresh_deletes_previous_tasks_that_are_no_longer_upcoming(calendar_service, mocker, monkeypatch):
    calendar_service.scheduled_task_ids = {"calendar:calendar-1:old-event:start"}
    calendar_service.calendar_api.get_upcoming_events.return_value = []
    datetime_mock = mocker.MagicMock(wraps=datetime)
    datetime_mock.now.return_value = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(service, "datetime", datetime_mock)
    monkeypatch.setattr(service.time, "time", lambda: 100)

    calendar_service._refresh()

    calendar_service.mqtt_client.publish.assert_any_call(
        TASK_TOPIC,
        json.dumps({"action": "delete", "id": "calendar:calendar-1:old-event:start"}),
        qos=1,
    )
    assert calendar_service.scheduled_task_ids == set()


def test_today_request_forces_summary_refresh(calendar_service, mocker, monkeypatch):
    calendar_service.calendar_api.get_upcoming_events.return_value = []
    datetime_mock = mocker.MagicMock(wraps=datetime)
    datetime_mock.now.return_value = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(service, "datetime", datetime_mock)
    monkeypatch.setattr(service.time, "time", lambda: 100)

    calendar_service._handle_message(TODAY_REQUEST_TOPIC, b"request")

    calendar_service.calendar_api.get_upcoming_events.assert_called_once()
    calendar_service.mqtt_client.publish.assert_called_once()


def test_unrelated_message_does_not_refresh_calendar(calendar_service):
    calendar_service._handle_message("other/topic", b"request")

    calendar_service.calendar_api.get_upcoming_events.assert_not_called()
    calendar_service.mqtt_client.publish.assert_not_called()
