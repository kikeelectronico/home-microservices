from typing import List

from domains.air.quality.bathroom import BathroomAirQualityHandler
from domains.air.quality.livingroom import LivingroomAirQualityHandler
from domains.air.temperature.bathroom import BathroomAirTemperatureHandler
from domains.air.temperature.bedroom import BedroomAirTemperatureHandler
from domains.air.temperature.livingroom_air_conditioner_fan_speed import LivingroomAirConditionerFanSpeedHandler
from domains.air.temperature.livingroom_air_conditioner_follow_me import LivingroomAirConditionerFollowMeHandler
from domains.air.temperature.livingroom_air_conditioner_turbo import LivingroomAirConditionerTurboHandler
from domains.air.temperature.livingroom_air_conditioner import LivingroomAirConditionerHandler
from domains.air.temperature.livingroom import LivingroomAirTemperatureHandler
from domains.light.bathroom import BathroomLightHandler
from domains.light.bathroom_brightness import BathroomBrightnessLightHandler
from domains.light.bathroom_color import BathroomColorLightHandler
from domains.light.bathroom_mirror import BathroomMirrorLightHandler
from domains.light.bedroom import BedroomLightHandler
from domains.light.bedroom_brightness import BedroomBrightnessLightHandler
from domains.light.bedroom_color import BedroomColorLightHandler
from domains.light.hallway import HallwayLightHandler
from domains.light.hallway_brightness import HallwayBrightnessLightHandler
from domains.light.kitchen import KitchenLightHandler
from domains.light.kitchen_color import KitchenColorLightHandler
from domains.light.livingroom import LivingroomLightHandler
from domains.light.livingroom_fairy_brightness import LivingroomFairyBrightneesLightHandler
from domains.light.livingroom_pyramid import LivingroomPyramidLightHandler
from domains.light.livingroom_sofa import LivingroomSofaLightHandler
from domains.light.livingroom_table_brightness import LivingroomTableBrightnessLightHandler
from domains.light.livingroom_table_color import LivingroomTableColorLightHandler
from domains.light.office import OfficeLightHandler
from domains.light.office_brightness import OfficeBrightnessLightHandler
from domains.light.workbench import WorkbenchLightHandler
from domains.notification.message.battery import BatteryNotificationMessageHandler
from domains.notification.message.power_alert import PowerAlertNotificationMessageHandler
from domains.notification.message.water_leak import WaterLeakNotificationMessageHandler
from domains.notification.voice.battery import BatteryNotificationVoiceHandler
from domains.notification.voice.night_time import NightTimeVoiceNotificationHandler
from domains.notification.voice.oscillation import OscillationNotificationVoiceHandler
from domains.notification.voice.power_alert import PowerAlertNotificationVoiceHandler
from domains.notification.voice.shower import ShowerVoiceNotificationHandler
from domains.notification.voice.water_leak import WaterLeakVoiceNotificationHandler
from domains.outlet.bathroom_radiator import BathroomRadiatorOutlethHandler
from domains.outlet.bedroom_fan import BedroomFanHandler
from domains.outlet.bedroom_radiator import BedroomRadiatorOutlethHandler
from domains.outlet.office_table import OfficeTableOutlethHandler
from domains.outlet.tv import TvOutlethHandler
from domains.outlet.water_heater import WaterHeaterOutlethHandler
from domains.outlet.water_heater_oscillation import WaterHeaterOscillationOutletHandler
from domains.presence.bathroom import BathroomPresenceHandler
from domains.presence.bedroom import BedroomPresenceHandler
from domains.presence.livingroom import LivingroomPresenceHandler
from domains.scenes.awake import AwakeSceneHandler
from domains.scenes.dim import DimSceneHandler
from domains.scenes.power_alert import PowerAlertSceneHandler
from domains.scenes.power_prealert import PowerPrealertSceneHandler
from domains.scenes.saving_session import SavingSessionSceneHandler
from domains.scenes.sensors import SensorsSceneHandler
from domains.scenes.shower import ShowerSceneHandler
from domains.scenes.shower_informed import ShowerInformedSceneHandler
from domains.scenes.shower_initiated import ShowerInitiatedSceneHandler
from domains.scenes.shower_waiting import ShowerWaitingSceneHandler
from domains.switch.prepare_home import PrepareHomeSwitchHandler
from engine.engine import Handler

def high_priority_handlers() -> List[Handler]:
    return [
        # BathroomAirQualityHandler(),
        # LivingroomAirQualityHandler(),
        # BathroomAirTemperatureHandler(),
        # BedroomAirTemperatureHandler(),
        # LivingroomAirConditionerFanSpeedHandler(),
        # LivingroomAirConditionerFollowMeHandler(),
        # LivingroomAirConditionerTurboHandler(),
        # LivingroomAirConditionerHandler(),
        # LivingroomAirTemperatureHandler(),
        BathroomBrightnessLightHandler(),
        BathroomColorLightHandler(),
        BathroomMirrorLightHandler(),
        BathroomLightHandler(),
        BedroomColorLightHandler(),
        BedroomBrightnessLightHandler(),
        BedroomLightHandler(),
        HallwayBrightnessLightHandler(),
        HallwayLightHandler(),
        KitchenColorLightHandler(),
        KitchenLightHandler(),
        LivingroomFairyBrightneesLightHandler(),
        LivingroomPyramidLightHandler(),
        LivingroomSofaLightHandler(),
        LivingroomTableBrightnessLightHandler(),
        LivingroomTableColorLightHandler(),
        LivingroomLightHandler(),
        OfficeBrightnessLightHandler(),
        OfficeLightHandler(),
        WorkbenchLightHandler(),
        # BatteryNotificationMessageHandler(),
        # PowerAlertNotificationMessageHandler(),
        # WaterLeakNotificationMessageHandler(),
        # BatteryNotificationVoiceHandler(),
        # NightTimeVoiceNotificationHandler(),
        # OscillationNotificationVoiceHandler(),
        # PowerAlertNotificationVoiceHandler(),
        # ShowerVoiceNotificationHandler(),
        # WaterLeakVoiceNotificationHandler(),
        # BathroomRadiatorOutlethHandler(),
        # BedroomFanHandler(),
        # BedroomRadiatorOutlethHandler(),
        OfficeTableOutlethHandler(),
        # TvOutlethHandler(),
        # WaterHeaterOscillationOutletHandler(),
        # WaterHeaterOutlethHandler(),
        BathroomPresenceHandler(),
        BedroomPresenceHandler(),
        LivingroomPresenceHandler(),
        # AwakeSceneHandler(),
        # DimSceneHandler(),
        # PowerAlertSceneHandler(),
        # PowerPrealertSceneHandler(),
        # SavingSessionSceneHandler(),
        # SensorsSceneHandler(),
        # ShowerInformedSceneHandler(),
        # ShowerInitiatedSceneHandler(),
        # ShowerWaitingSceneHandler(),
        # ShowerSceneHandler(),
        # PrepareHomeSwitchHandler(),
    ]

def low_priority_handlers() -> List[Handler]:
    return [
        BathroomAirQualityHandler(),
        LivingroomAirQualityHandler(),
        BathroomAirTemperatureHandler(),
        BedroomAirTemperatureHandler(),
        LivingroomAirConditionerFanSpeedHandler(),
        LivingroomAirConditionerFollowMeHandler(),
        LivingroomAirConditionerTurboHandler(),
        LivingroomAirConditionerHandler(),
        LivingroomAirTemperatureHandler(),
        # BathroomBrightnessLightHandler(),
        # BathroomColorLightHandler(),
        # BathroomMirrorLightHandler(),
        # BathroomLightHandler(),
        # BedroomColorLightHandler(),
        # BedroomBrightnessLightHandler(),
        # BedroomLightHandler(),
        # HallwayBrightnessLightHandler(),
        # HallwayLightHandler(),
        # KitchenColorLightHandler(),
        # KitchenLightHandler(),
        # LivingroomFairyBrightneesLightHandler(),
        # LivingroomPyramidLightHandler(),
        # LivingroomSofaLightHandler(),
        # LivingroomTableBrightnessLightHandler(),
        # LivingroomTableColorLightHandler(),
        # LivingroomLightHandler(),
        # OfficeBrightnessLightHandler(),
        # OfficeLightHandler(),
        # WorkbenchLightHandler(),
        BatteryNotificationMessageHandler(),
        PowerAlertNotificationMessageHandler(),
        WaterLeakNotificationMessageHandler(),
        BatteryNotificationVoiceHandler(),
        NightTimeVoiceNotificationHandler(),
        OscillationNotificationVoiceHandler(),
        PowerAlertNotificationVoiceHandler(),
        ShowerVoiceNotificationHandler(),
        WaterLeakVoiceNotificationHandler(),
        BathroomRadiatorOutlethHandler(),
        BedroomFanHandler(),
        BedroomRadiatorOutlethHandler(),
        # OfficeTableOutlethHandler(),
        TvOutlethHandler(),
        WaterHeaterOscillationOutletHandler(),
        WaterHeaterOutlethHandler(),
        # BathroomPresenceHandler(),
        # BedroomPresenceHandler(),
        # LivingroomPresenceHandler(),
        AwakeSceneHandler(),
        DimSceneHandler(),
        PowerAlertSceneHandler(),
        PowerPrealertSceneHandler(),
        SavingSessionSceneHandler(),
        SensorsSceneHandler(),
        ShowerInformedSceneHandler(),
        ShowerInitiatedSceneHandler(),
        ShowerWaitingSceneHandler(),
        ShowerSceneHandler(),
        PrepareHomeSwitchHandler(),
    ]
