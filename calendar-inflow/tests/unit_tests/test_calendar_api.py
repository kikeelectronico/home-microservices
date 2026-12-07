from datetime import datetime, timezone

from calendar_api import GoogleCalendarApi


def test_get_upcoming_events_fetches_each_calendar_and_paginates(mocker):
    calendar_api = GoogleCalendarApi.__new__(GoogleCalendarApi)
    calendar_api._api = mocker.MagicMock()
    calendar_api._calendar_names = {}
    responses = [
        {
            "summary": "Personal",
            "items": [{"id": "event-1"}],
            "nextPageToken": "next-page",
        },
        {"items": [{"id": "event-2"}]},
        {"summary": "Work", "items": [{"id": "event-3"}]},
    ]
    calendar_api._api.events.return_value.list.return_value.execute.side_effect = responses
    now = datetime(2026, 6, 3, 9, 0, tzinfo=timezone.utc)

    events = calendar_api.get_upcoming_events(["calendar-1", "calendar-2"], now)

    assert events == [
        {"id": "event-1", "calendarId": "calendar-1", "calendarName": "Personal"},
        {"id": "event-2", "calendarId": "calendar-1", "calendarName": "Personal"},
        {"id": "event-3", "calendarId": "calendar-2", "calendarName": "Work"},
    ]
    assert [call.kwargs for call in calendar_api._api.events.return_value.list.call_args_list] == [
        {
            "calendarId": "calendar-1",
            "timeMin": "2026-06-03T09:00:00+00:00",
            "timeMax": "2026-06-10T09:00:00+00:00",
            "singleEvents": True,
            "orderBy": "startTime",
            "maxResults": 2500,
            "pageToken": None,
        },
        {
            "calendarId": "calendar-1",
            "timeMin": "2026-06-03T09:00:00+00:00",
            "timeMax": "2026-06-10T09:00:00+00:00",
            "singleEvents": True,
            "orderBy": "startTime",
            "maxResults": 2500,
            "pageToken": "next-page",
        },
        {
            "calendarId": "calendar-2",
            "timeMin": "2026-06-03T09:00:00+00:00",
            "timeMax": "2026-06-10T09:00:00+00:00",
            "singleEvents": True,
            "orderBy": "startTime",
            "maxResults": 2500,
            "pageToken": None,
        },
    ]
