import logging

from calendar_api import GoogleCalendarApi
from constants import HEARTBEAT_TOPIC, SLEEP_TIME, TODAY_REQUEST_TOPIC
from mqtt import set_mqtt_client
from service import CalendarInflowService
from settings import Settings
from shutdown import register_shutdown_handlers, stop_requested, wait_for_stop

# Main entry point
def main():
  # Register shutdown handlers
  register_shutdown_handlers()

  # Load settings
  settings = Settings()
  settings.load_settings()

  # Configure logging
  logging.basicConfig(
    level=logging.INFO,
    format=(
      "%(asctime)s %(levelname)-8s %(name)-12s %(message)s"
      if settings.env == "dev"
      else "%(message)s"
    )
  )
  logging.info("Starting %s", settings.service_id)

  # Instantiate objects
  calendar_api = GoogleCalendarApi()
  calendar_ids = list(dict.fromkeys(
    calendar_id.strip()
    for calendar_id in settings.calendar_ids.split(",")
    if calendar_id.strip()
  ))
  service = CalendarInflowService(calendar_ids, calendar_api)
  mqtt_client = set_mqtt_client(
    settings.mqtt_host,
    settings.mqtt_port,
    settings.mqtt_user,
    settings.mqtt_pass,
    settings.service_id,
    subscriptions=[TODAY_REQUEST_TOPIC],
    message_handler=service._handle_message
  )
  service.initialize(mqtt_client)

  try:
    # Main loop
    mqtt_client.loop_start()

    while not stop_requested():
      service.update_if_due()

      mqtt_client.publish(HEARTBEAT_TOPIC, settings.service_id)

      wait_for_stop(SLEEP_TIME)
  finally:
    # Clean shutdown
    logging.info("Disconnecting from the MQTT broker.")
    try:
      mqtt_client.loop_stop()
    finally:
      mqtt_client.disconnect()
    logging.info("Shutdown completed.")

if __name__ == "__main__":
  main()
