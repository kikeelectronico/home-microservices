import logging
from typing import List

from shared.context import Context
from shared.power import canAddPowerLoad, isLowerPriorityDeviceOn, isHigherPriorityDeviceOn, getLowerPriorityDevicesToTurnOff

BATHROOM_RADIATOR_POWER = 2000

class BathroomRadiatorOutlethHandler:
    def can_handle(self, event: dict) -> bool:
        return event.get("type") == "device_param_update" and \
            ((event.get("device_id") == "scene_power_prealert" and \
            event.get("param") == "enable") or \
            (event.get("device_id") == "thermostat_bathroom" and \
            event.get("param") == "thermostatMode") or \
            (event.get("device_id") == "thermostat_bathroom" and \
            event.get("param") == "thermostatTemperatureAmbient") or \
            (event.get("device_id") == "thermostat_bathroom" and \
            event.get("param") == "thermostatTemperatureSetpoint"))

    def handle(self, event: dict, context: Context) -> List[dict]:

        actions =  []

        def shouldHeat(context, thermostat_id, radiator_id, sensor_id = None, rule_14 = False):
            current_thermostat_mode = context.get(thermostat_id, "thermostatMode")
            if not rule_14:
                if current_thermostat_mode is None:
                    logging.warning("Cannot evaluate bathroom heating: thermostat mode is unavailable")
                    return None
                if current_thermostat_mode != "heat":
                    return False

            if sensor_id is not None and not rule_14:
                sensor_open_percent = context.get(sensor_id, "openPercent")
                if not isinstance(sensor_open_percent, (int, float)):
                    logging.warning("Cannot evaluate bathroom heating: door sensor state is unavailable")
                    return None
                if sensor_open_percent == 100:
                    return False

            if rule_14:
                desired_set_point = 14
            else:
                desired_set_point = context.get(thermostat_id, "thermostatTemperatureSetpoint")
                if not isinstance(desired_set_point, (int, float)):
                    logging.warning(
                        "Cannot evaluate bathroom heating: invalid setpoint %r",
                        desired_set_point
                    )
                    return None

            current_thermostat_temperature_ambient = context.get(thermostat_id, "thermostatTemperatureAmbient")
            if not isinstance(current_thermostat_temperature_ambient, (int, float)):
                logging.warning(
                    "Cannot evaluate bathroom heating: invalid ambient temperature %r",
                    current_thermostat_temperature_ambient
                )
                return None

            if current_thermostat_temperature_ambient < desired_set_point:
                return True
            if current_thermostat_temperature_ambient > desired_set_point:
                return False
            radiator_on = context.get(radiator_id, "on")
            if not isinstance(radiator_on, bool):
                logging.warning("Cannot evaluate bathroom heating: radiator state is unavailable")
                return None
            return radiator_on

        if event.get("device_id") == "scene_power_prealert":
            if event.get("value"):
                if not isLowerPriorityDeviceOn(context, "9339195d-75c3-4fc1-aeac-03f8af899e40_1"):
                    if context.get("9339195d-75c3-4fc1-aeac-03f8af899e40_1", "on"):
                        actions.append({
                            "type": "device_param_update",
                            "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                            "param": "on",
                            "value": False
                        })
            else:
                desired_on = shouldHeat(context, "thermostat_bathroom", "9339195d-75c3-4fc1-aeac-03f8af899e40_1")
                if desired_on is None:
                    return actions
                if context.get("9339195d-75c3-4fc1-aeac-03f8af899e40_1", "on") != desired_on:
                    if desired_on:
                        if not context.get("scene_saving_session", "enable"):
                            if isHigherPriorityDeviceOn(context, "9339195d-75c3-4fc1-aeac-03f8af899e40_1"):
                                if canAddPowerLoad(context, BATHROOM_RADIATOR_POWER):
                                    actions.append({
                                        "type": "device_param_update",
                                        "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                                        "param": "on",
                                        "value": True
                                    })
                    else:
                        actions.append({
                            "type": "device_param_update",
                            "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                            "param": "on",
                            "value": False
                        })
        else:
            desired_on = shouldHeat(context, "thermostat_bathroom", "9339195d-75c3-4fc1-aeac-03f8af899e40_1")
            if desired_on is None:
                return actions
            if context.get("9339195d-75c3-4fc1-aeac-03f8af899e40_1", "on") != desired_on:
                if desired_on:
                    if not context.get("scene_saving_session", "enable"):
                        if canAddPowerLoad(context, BATHROOM_RADIATOR_POWER):
                            actions.append({
                                "type": "device_param_update",
                                "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                                "param": "on",
                                "value": True
                            })
                        else:
                            devices_to_turn_off = getLowerPriorityDevicesToTurnOff(context, "9339195d-75c3-4fc1-aeac-03f8af899e40_1", BATHROOM_RADIATOR_POWER)
                            if len(devices_to_turn_off) > 0:
                                for device_to_turn_off in devices_to_turn_off:
                                    actions.append({
                                        "type": "device_param_update",
                                        "device_id": device_to_turn_off,
                                        "param": "on",
                                        "value": False
                                    })
                                actions.append({
                                    "type": "device_param_update",
                                    "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                                    "param": "on",
                                    "value": True
                                })
                else:
                    actions.append({
                        "type": "device_param_update",
                        "device_id": "9339195d-75c3-4fc1-aeac-03f8af899e40_1",
                        "param": "on",
                        "value": desired_on
                    })

        return actions
