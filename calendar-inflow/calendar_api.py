from datetime import timedelta

import google.auth
from googleapiclient.discovery import build

from constants import EVENT_LOOKAHEAD_DAYS


class GoogleCalendarApi:
  def __init__(self):
    credentials, _ = google.auth.default(
      scopes=["https://www.googleapis.com/auth/calendar.events.readonly"]
    )
    self._api = build("calendar", "v3", credentials=credentials, cache_discovery=False)
    self._calendar_names = {}

  def get_upcoming_events(self, calendar_ids, now):
    """Return expanded events from now through the configured look-ahead."""
    time_min = now.isoformat()
    time_max = (now + timedelta(days=EVENT_LOOKAHEAD_DAYS)).isoformat()
    events = []

    for calendar_id in calendar_ids:
      page_token = None
      while True:
        response = self._api.events().list(
          calendarId=calendar_id,
          timeMin=time_min,
          timeMax=time_max,
          singleEvents=True,
          orderBy="startTime",
          maxResults=2500,
          pageToken=page_token
        ).execute()
        calendar_name = response.get(
          "summary",
          self._calendar_names.get(calendar_id, calendar_id)
        )
        self._calendar_names[calendar_id] = calendar_name

        for event in response.get("items", []):
          event["calendarId"] = calendar_id
          event["calendarName"] = calendar_name
          events.append(event)

        page_token = response.get("nextPageToken")
        if not page_token:
          break

    return events
