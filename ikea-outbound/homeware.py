import logging

import requests

REQUEST_TIMEOUT = 5


class Homeware:

  def __init__(self, url, token):
    self.__url = url
    self.__token = token

  # Get a device state from Homeware API
  def get(self, id, param):
    try:
      url = f"{self.__url}/api/devices/{id}/states/{param}"
      headers = {"Authorization": "bearer " + self.__token}
      response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
      if response.status_code == 200:
        return response.json()
      logging.warning("Fail to get Homeware status. Status code: %s", response.status_code)
    except (requests.RequestException, ValueError) as exc:
      logging.warning("Fail to get Homeware status: %s", exc)
    return None