# pylint: disable=import-error
from machine import Pin

from espinenode.handlers.base_handler import BaseHandler

COLOURS : dict[str, tuple[bool, bool, bool]] = {
    'off'    : (False, False, False),
    'red'    : (True, False, False),
    'green'  : (False, True, False),
    'blue'   : (False, False, True),
    'yellow' : (True, True, False),
    'cyan'   : (False, True, True),
    'purple' : (True, False, True),
    'white'  : (True, True, True),
}


class DigitalRgbLedHandler(BaseHandler):
    def __init__(self, red_pin: int, green_pin: int, blue_pin: int):
        self.red   = Pin(red_pin, Pin.OUT)
        self.green = Pin(green_pin, Pin.OUT)
        self.blue  = Pin(blue_pin, Pin.OUT)

    async def handle(self, payload: dict[str, ...]) -> None:
        colour = payload.get('colour', 'off').lower()
        red, green, blue = COLOURS.get(colour, (False, False, False))

        self._set_colour(red, green, blue)

    async def stop(self) -> None:
        self._set_colour(False, False, False)

    def _set_colour(self, red: bool, green: bool, blue: bool) -> None:
        self.red.value(1 if red else 0)
        self.green.value(1 if green else 0)
        self.blue.value(1 if blue else 0)
