from typing import List

from shared.context import Context


class LivingroomAirConditionerHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            ((event.get("device_id") == "thermostat_livingroom" and \
            (event.get("param") == "thermostatMode" or \
            event.get("param") == "thermostatTemperatureSetpoint" or \
            event.get("param") == "thermostatTemperatureAmbient")) or \
            (event.get("device_id") == "e5e5dd62-a2d8-40e1-b8f6-a82db6ed84f4" and \
            event.get("param") == "openPercent"))

    def handle(self, event: dict, context: Context) -> List[dict]:
        actions = []

        if event.get("device_id") == "e5e5dd62-a2d8-40e1-b8f6-a82db6ed84f4":
            current_thermostat_mode = context.get("ac_001", "thermostatMode")
            if event.get("value") > 0:
                if current_thermostat_mode in ["heat", "cool"]:
                    actions.append({
                        "type": "device_param_update",
                        "device_id": "ac_001",
                        "param": "thermostatMode",
                        "value": "off"
                    })
            else:
                thermostat_mode = context.get("thermostat_livingroom", "thermostatMode")
                if thermostat_mode in ["heat", "cool"]:
                    if current_thermostat_mode != thermostat_mode:
                        actions.append({
                            "type": "device_param_update",
                            "device_id": "ac_001",
                            "param": "thermostatMode",
                            "value": thermostat_mode
                        })

        elif event.get("device_id") == "thermostat_livingroom":
            update_air_conditioner = True
            if event.get("param") == "thermostatMode":
                if context.get("e5e5dd62-a2d8-40e1-b8f6-a82db6ed84f4", "openPercent") > 0:
                    if event.get("value") in ["heat", "cool"]:
                        update_air_conditioner = False

            if update_air_conditioner:
                actions.append({
                    "type": "device_param_update",
                    "device_id": "ac_001",
                    "param": event["param"],
                    "value": event["value"],
                })

        return actions
