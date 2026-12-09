import logging

from constants import TOPICS
from homeware import Homeware
from ikea import Ikea
from mqtt import set_mqtt_client
from service import IkeaOutboundService
from settings import Settings
from shutdown import register_shutdown_handlers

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
  ikea = Ikea(settings.ikea_host, settings.ikea_token)
  homeware = Homeware(settings.homeware_api_url, settings.homeware_api_key)
  service = IkeaOutboundService(ikea, homeware)
  mqtt_client = set_mqtt_client(
    settings.mqtt_host,
    settings.mqtt_port,
    settings.mqtt_user,
    settings.mqtt_pass,
    settings.service_id,
    subscriptions=TOPICS,
    message_handler=service._handle_message
  )

  try:
    # Main loop
    mqtt_client.loop_start()
    service.run()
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
