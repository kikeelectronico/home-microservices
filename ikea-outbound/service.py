import json
import logging

from shutdown import stop_requested, wait_for_stop
import state_handlers


STATE_HANDLERS = {
  "on": state_handlers.on,
  "currentModeSettings": state_handlers.air_purifier,
  "currentFanSpeedSetting": state_handlers.air_purifier
}


class IkeaOutboundService:

  def __init__(self, ikea, homeware):
    self.ikea = ikea
    self.homeware = homeware

  def run(self):
    while not stop_requested():
      wait_for_stop(1)

  def _handle_message(self, topic, payload):
    parts = topic.split("/")
    if len(parts) != 3:
      logging.warning("Unexpected topic %s", topic)
      return
    _, ikea_id, param = parts

    try:
      value = json.loads(payload)
    except (json.JSONDecodeError, TypeError):
      # Cadenas sin comillas (p. ej. Media)
      value = payload.decode("utf-8", errors="replace") if isinstance(payload, bytes) else payload
    if isinstance(value, dict) and param in value:
      value = value[param]

    try:
      self._handle_state(ikea_id, {param: value})
    except Exception:
      logging.exception("Error handling %s", topic)

  def _handle_state(self, ikea_id, state):
    for param, handler in STATE_HANDLERS.items():
      if param in state:
        handler(self.ikea, self.homeware, ikea_id, state)
        return