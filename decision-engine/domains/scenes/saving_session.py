from typing import List

from shared.context import Context

class SavingSessionSceneHandler:
    def can_handle(self, event: dict) -> bool:
        return (event.get("type") == "calendar_event_started" or \
            event.get("type") == "calendar_event_ended") and \
            event.get("name") == "Saving session"

    def handle(self, event: dict, context: Context) -> List[dict]:

        actions =  []

        if event.get("type") == "calendar_event_started":
            actions.append({
                "type": "device_param_update",
                "device_id": "scene_saving_session",
                "param": "enable",
                "value": True
            })
        elif event.get("type") == "calendar_event_ended":
            actions.append({
                "type": "device_param_update",
                "device_id": "scene_saving_session",
                "param": "enable",
                "value": False
            })

        return actions
