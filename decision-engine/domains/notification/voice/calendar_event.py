from typing import List

from shared.context import Context


class CalendarEventVoiceHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "calendar_event_started" or \
            event.get("type") == "calendar_event_ended"

    def handle(self, event: dict, context: Context) -> List[dict]:
        actions = []

        if event.get("type") == "calendar_event_started":
            actions.append({
                "type": "notification_voice_alert",
                "text": f"Empieza el evento {event.get('name')} del calendario {event.get('calendar_name')}.",
            })
        else:
            actions.append({
                "type": "notification_voice_alert",
                "text": f"Ha terminado el evento {event.get('name')} del calendario {event.get('calendar_name')}.",
            })

        return actions
