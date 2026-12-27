from typing import List

from shared.context import Context


class LivingroomAirConditionerFollowMeHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            event.get("device_id") == "thermostat_livingroom" and \
            event.get("param") == "thermostatMode"

    def handle(self, event: dict, context: Context) -> List[dict]:
        actions = []

        currentToggleSettings = context.get("ac_001", "currentToggleSettings")
        
        if event.get("value") == "off":
            currentToggleSettings["Follow me"]  = False
        # elif event.get("value") == "heat":
        #     currentToggleSettings["Follow me"]  = True

        actions.append({
            "type": "device_param_update",
            "device_id": "ac_001",
            "param": "currentToggleSettings",
            "value": currentToggleSettings
        })

        return actions
