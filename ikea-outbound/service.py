import json
import logging

from shutdown import stop_requested, wait_for_stop
import state_handlers


STATE_HANDLERS = {
  ("currentModeSettings", "currentFanSpeedSetting"): state_handlers.air_purifier,
  ("on",): state_handlers.on
}


class IkeaOutboundService:

  def __init__(self, ikea):
    self.ikea = ikea

  def run(self):
    while not stop_requested():
      wait_for_stop(1)

  def _handle_message(self, topic, payload):
    parts = topic.split("/")
    ikea_id = parts[1]
    try:
      value = json.loads(payload)
    except (json.JSONDecodeError, TypeError):
      logging.warning("Invalid JSON payload on %s: %r", topic, payload)
      return

    if len(parts) == 3:
      # Subtopic: se construye el JSON parcial
      param = parts[2]
      if isinstance(value, dict) and param in value:
        value = value[param]
      state = {param: value}
    else:
      # Topic raíz: llega JSON completo
      if not isinstance(value, dict):
        logging.warning("Invalid payload type on %s: %r", topic, value)
        return
      state = value

    try:
      self._handle_state(ikea_id, state)
    except Exception:
      logging.exception("Error handling %s", topic)

  def _handle_state(self, ikea_id, state):
    for required_paths, handler in STATE_HANDLERS.items():
      if all(path in state for path in required_paths):
        handler(self.ikea, ikea_id, state)
        return
