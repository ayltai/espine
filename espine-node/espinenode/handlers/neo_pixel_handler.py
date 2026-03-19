# pylint: disable=import-error
from machine import Pin
# pylint: disable=import-error
from neopixel import NeoPixel

from espinenode.handlers.base_handler import BaseHandler


class NeoPixelHandler(BaseHandler):
    def __init__(self, pin_number: int = 48, num_pixels: int = 1):
        self.pin      = Pin(pin_number, Pin.OUT)
        self.neopixel = NeoPixel(self.pin, num_pixels)

        self._set_colour((0, 0, 0))

    async def handle(self, payload: dict[str, ...]) -> None:
        r : int = int(payload.get('r', 0))
        g : int = int(payload.get('g', 0))
        b : int = int(payload.get('b', 0))

        self._set_colour((r, g, b))

    async def stop(self) -> None:
        self._set_colour((0, 0, 0))

    def _set_colour(self, colour: tuple[int, int, int]):
        for i in range(len(self.neopixel)):
            self.neopixel[i] = colour

        self.neopixel.write()
