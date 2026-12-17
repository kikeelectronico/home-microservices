from typing import List

from shared.context import Context


class LivingroomAirConditionerFanSpeedHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            event.get("device_id") == "thermostat_livingroom" and \
            (event.get("param") == "thermostatMode" or \
            event.get("param") == "thermostatTemperatureAmbient" or \
            event.get("param") == "thermostatTemperatureSetpoint")

    def handle(self, event: dict, context: Context) -> List[dict]:
        actions = []

        thermostat_mode = event.get("value") if event.get("param") == "thermostatMode" \
            else context.get("thermostat_livingroom", "thermostatMode")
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

            current_fan_speed = context.get("ac_001", "currentFanSpeedSetting")
            match current_fan_speed:
                case "Alta":
                    if temperature_error >= 1.5:
                        desired_fan_speed = "Alta"
                    elif temperature_error >= 0.5:
                        desired_fan_speed = "Media"
                    else:
                        desired_fan_speed = "Baja"
                case "Media":
                    if temperature_error >= 2:
                        desired_fan_speed = "Alta"
                    elif temperature_error >= 0.5:
                        desired_fan_speed = "Media"
                    else:
                        desired_fan_speed = "Baja"
                case _:
                    if temperature_error >= 2.5:
                        desired_fan_speed = "Alta"
                    elif temperature_error >= 1.5:
                        desired_fan_speed = "Media"
                    else:
                        desired_fan_speed = "Baja"

            if current_fan_speed != desired_fan_speed:
                actions.append({
                    "type": "device_param_update",
                    "device_id": "ac_001",
                    "param": "currentFanSpeedSetting",
                    "value": desired_fan_speed
                })

        return actions
