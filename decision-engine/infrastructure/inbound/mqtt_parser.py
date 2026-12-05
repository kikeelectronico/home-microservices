import json
import logging
from typing import Any, Dict

def payload_parser(payload: str):
    payload = payload.strip()
    try:
       return json.loads(payload)
    except:
        if payload.lower() == "true":
            return True
        elif payload.lower() == "false":
            return False
        return payload

def mqtt_to_event(topic: str, payload: str) -> Dict[str, Any]:
    if topic.startswith("calendar/event/"):
        _, _, event_state = topic.split("/")
        value = payload_parser(payload)
        if isinstance(value, dict):
            return {
                "type": f"calendar_event_{event_state}",
                **value
            }
    elif topic.startswith("device/"):
        _, device_id, param = topic.split("/")
        value = payload_parser(payload)

        if value is not None:
            return {
                "type": "device_param_update",
                "device_id": device_id,
                "param": param,
                "value": value
            }
    elif topic.startswith("oscillation/"):
            _, device_id, param = topic.split("/")
            value = payload_parser(payload)
    
            if value is not None:
                return {
                    "type": "oscillation",
                    "device_id": device_id,
                    "param": param,
                    "value": value
                }

    return None
