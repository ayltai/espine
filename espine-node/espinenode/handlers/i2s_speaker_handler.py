# pylint: disable=no-name-in-module
from asyncio import sleep_ms
# pylint: disable=import-error
from machine import I2S, Pin

from espinenode.handlers.base_handler import BaseHandler
from espinenode.utils.logging import log_error


class I2SSpeakerHandler(BaseHandler):
    def __init__(self, din_pin: int, sck_pin: int, ws_pin: int, sample_rate: int = 16_000, buffer_size: int = 16384):
        self.audio_out = I2S(0, sck=Pin(sck_pin), ws=Pin(ws_pin), sd=Pin(din_pin), mode=I2S.TX, bits=16, format=I2S.MONO, rate=sample_rate, ibuf=buffer_size)
        self.active    = False

    async def handle(self, payload: dict[str, ...]) -> None:
        if 'active' in payload:
            self.active = payload.get('active', False)

    async def stop(self) -> None:
        self.active = False

    async def start(self, receiver) -> None:
        _audio_out = self.audio_out

        try:
            while True:
                if self.active:
                    try:
                        _audio_out.write(await receiver())
                    # pylint: disable=broad-except
                    except Exception as e:
                        log_error(e)
                else:
                    await sleep_ms(100)
        finally:
            _audio_out.deinit()
