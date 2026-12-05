import json
import logging
import time
from datetime import datetime

from constants import (
  CALENDAR_INTERVAL,
  EVENT_ENDED_TOPIC,
  EVENT_STARTED_TOPIC,
  TASK_TOPIC,
  TODAY_REQUEST_TOPIC,
  TODAY_TOPIC
)


class CalendarInflowService:
  def __init__(self, calendar_ids, calendar_api):
    self.calendar_ids = calendar_ids
    self.calendar_api = calendar_api
    self.mqtt_client = None
    self.last_poll_timestamp = 0
    self.last_today_payload = None
    self.scheduled_task_ids = set()

  def initialize(self, mqtt_client):
    self.mqtt_client = mqtt_client

  def update_if_due(self):
    if time.time() - self.last_poll_timestamp < CALENDAR_INTERVAL:
      return

    self._refresh()

  def _refresh(self, force_summary=False):
    try:
      now = datetime.now().astimezone()
      events = self.calendar_api.get_upcoming_events(self.calendar_ids, now)
      self._publish_today(events, now, force=force_summary)
      self._publish_event_schedule(events, now)
    except Exception:
      logging.exception("Failed to update Google Calendar data")
    finally:
      self.last_poll_timestamp = time.time()

  def _publish_today(self, events, now, force=False):
    today = now.date()
    today_events = [
      self._event_summary(event)
      for event in events
      if self._event_local_date(event, now) == today
    ]
    today_events.sort(key=lambda event: (event["start"], event["calendar_name"], event["id"]))
    payload = {"date": today.isoformat(), "events": today_events}

    if force or payload != self.last_today_payload:
      self.mqtt_client.publish(TODAY_TOPIC, json.dumps(payload), qos=1, retain=True)
      self.last_today_payload = payload

  def _publish_event_schedule(self, events, now):
    tasks = {}
    for event in events:
      start = event.get("start", {})
      end = event.get("end", {})
      if (
        event.get("status") == "cancelled"
        or "dateTime" not in start
        or "dateTime" not in end
      ):
        continue

      start_time = self._parse_datetime(start["dateTime"])
      end_time = self._parse_datetime(end["dateTime"])
      event_id = f"calendar:{event['calendarId']}:{event['id']}:{start['dateTime']}"
      event_payload = {
        "id": event.get("id"),
        "name": event.get("summary", "(sin título)"),
        "calendar_id": event["calendarId"],
        "calendar_name": event["calendarName"],
        "start": start["dateTime"],
        "end": end["dateTime"]
      }

      if start_time > now:
        tasks[event_id] = {
          "action": "set",
          "id": event_id,
          "time": start_time.timestamp(),
          "asserts": [],
          "target": {
            "topic": EVENT_STARTED_TOPIC,
            "payload": event_payload
          }
        }

      if end_time > now:
        end_task_id = f"{event_id}:end"
        tasks[end_task_id] = {
          "action": "set",
          "id": end_task_id,
          "time": end_time.timestamp(),
          "asserts": [],
          "target": {
            "topic": EVENT_ENDED_TOPIC,
            "payload": event_payload
          }
        }

    for task_id in self.scheduled_task_ids - tasks.keys():
      self.mqtt_client.publish(TASK_TOPIC, json.dumps({
        "action": "delete",
        "id": task_id
      }), qos=1)

    # Delete before setting each current task so refreshes update an existing
    # task without adding duplicates to the scheduler's in-memory queue.
    for task_id, task in tasks.items():
      self.mqtt_client.publish(TASK_TOPIC, json.dumps({
        "action": "delete",
        "id": task_id
      }), qos=1)
      self.mqtt_client.publish(TASK_TOPIC, json.dumps(task), qos=1)

    self.scheduled_task_ids = set(tasks)

  def _event_summary(self, event):
    start = event.get("start", {})
    end = event.get("end", {})
    all_day = "date" in start

    if all_day:
      start_value = start["date"]
      end_value = end.get("date")
    else:
      start_value = self._parse_datetime(start["dateTime"]).astimezone().isoformat()
      end_value = self._parse_datetime(end["dateTime"]).astimezone().isoformat()

    return {
      "id": event.get("id"),
      "name": event.get("summary", "(sin título)"),
      "calendar_id": event["calendarId"],
      "calendar_name": event["calendarName"],
      "start": start_value,
      "end": end_value,
      "all_day": all_day
    }

  def _event_local_date(self, event, now):
    start = event.get("start", {})
    if "date" in start:
      return datetime.fromisoformat(start["date"]).date()
    if "dateTime" in start:
      return self._parse_datetime(start["dateTime"]).astimezone(now.tzinfo).date()
    return None

  def _parse_datetime(self, value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

  def _handle_message(self, topic, payload):
    if topic == TODAY_REQUEST_TOPIC:
      self._refresh(force_summary=True)
