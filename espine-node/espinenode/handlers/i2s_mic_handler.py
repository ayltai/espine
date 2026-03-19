# pylint: disable=no-name-in-module
from asyncio import sleep_ms
from struct import pack_into, unpack_from

# pylint: disable=import-error
from machine import I2S, Pin

from espinenode.handlers.base_handler import BaseHandler
from espinenode.utils.logging import log_error

BLOCK_SAMPLES : int = 128
SAMPLE_BITS   : int = 32


class I2SMicHandler(BaseHandler):
    def __init__(self, sd_pin: int, sck_pin: int, ws_pin: int, sample_rate: int = 16_000, buffer_size: int = 8192):
        self.audio_in = I2S(1, sck=Pin(sck_pin), ws=Pin(ws_pin), sd=Pin(sd_pin), mode=I2S.RX, bits=SAMPLE_BITS, format=I2S.MONO, rate=sample_rate, ibuf=buffer_size)
        self.active   = False

    async def handle(self, payload: dict[str, ...]) -> None:
        if 'active' in payload:
            self.active = payload.get('active', False)

    async def stop(self) -> None:
        self.active = False

    async def start(self, sender) -> None:
        _readinto   = self.audio_in.readinto
        _in_buffer  = bytearray(BLOCK_SAMPLES * (SAMPLE_BITS // 8))
        _out_buffer = bytearray(BLOCK_SAMPLES * 2)

        try:
            while True:
                if self.active:
                    try:
                        bytes_read = _readinto(_in_buffer)
                        if bytes_read > 0:
                            for i in range(BLOCK_SAMPLES):
                                pack_into('<h', _out_buffer, i * 2, (unpack_from('<i', _in_buffer, i * 4)[0]) >> 16)

                            try:
                                await sender(memoryview(_out_buffer))
                            # pylint: disable=broad-except
                            except Exception as e:
                                log_error(e)

                        await sleep_ms(0)
                    # pylint: disable=broad-except
                    except Exception as e:
                        log_error(e)
                else:
                    await sleep_ms(100)
        finally:
            self.audio_in.deinit()
