from typing import List

from shared.context import Context


class LivingroomAirConditionerTurboHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            event.get("device_id") == "thermostat_livingroom" and \
            (event.get("param") == "thermostatTemperatureAmbient" or \
            event.get("param") == "thermostatTemperatureSetpoint")

    def handle(self, event: dict, context: Context) -> List[dict]:
        actions = []

        current_toggle_settings = context.get("ac_001", "currentToggleSettings")
        if current_toggle_settings.get("Turbo"):
            thermostat_mode = context.get("thermostat_livingroom", "thermostatMode")
            if thermostat_mode in ["heat", "cool"]:
                thermostat_temperature_ambient = event.get("value") \
                    if event.get("param") == "thermostatTemperatureAmbient" \
                    else context.get("thermostat_livingroom", "thermostatTemperatureAmbient")

                thermostat_temperature_setpoint = event.get("value") \
                    if event.get("param") == "thermostatTemperatureSetpoint" \
                    else context.get("thermostat_livingroom", "thermostatTemperatureSetpoint")

                if thermostat_mode == "heat":
                    temperature_error = thermostat_temperature_setpoint - thermostat_temperature_ambient
                else:
                    temperature_error = thermostat_temperature_ambient - thermostat_temperature_setpoint

                if temperature_error <= 0:
                    currentToggleSettings = context.get("ac_001", "currentToggleSettings")
                    currentToggleSettings["Turbo"]  = False
                    actions.append({
                        "type": "device_param_update",
                        "device_id": "ac_001",
                        "param": "currentToggleSettings",
                        "value": currentToggleSettings
                    })

        return actions
