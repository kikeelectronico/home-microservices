from typing import List

from shared.context import Context


class LivingroomAirConditionerHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            event.get("device_id") == "thermostat_livingroom" and \
            (event.get("param") == "thermostatMode" or \
            event.get("param") == "thermostatTemperatureSetpoint" or \
            event.get("param") == "thermostatTemperatureAmbient")

    def handle(self, event: dict, context: Context) -> List[dict]:
        return [{
            "type": "device_param_update",
            "device_id": "ac_001",
            "param": event["param"],
            "value": event["value"],
        }]
