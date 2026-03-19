# pylint: disable=import-error
from machine import Pin, PWM

from espinenode.handlers.base_handler import BaseHandler


class DualMotorHandler(BaseHandler):
    def __init__(self, pwm_left_pin_num: int, pwm_right_pin_num: int, in_left_1_pin_num: int, in_left_2_pin_num: int, in_right_1_pin_num: int, in_right_2_pin_num: int, freq: int = 1000):
        self.pwm_left   : PWM = PWM(Pin(pwm_left_pin_num), freq=freq)
        self.pwm_right  : PWM = PWM(Pin(pwm_right_pin_num), freq=freq)
        self.in_left_1  : Pin = Pin(in_left_1_pin_num, Pin.OUT)
        self.in_left_2  : Pin = Pin(in_left_2_pin_num, Pin.OUT)
        self.in_right_1 : Pin = Pin(in_right_1_pin_num, Pin.OUT)
        self.in_right_2 : Pin = Pin(in_right_2_pin_num, Pin.OUT)

    async def handle(self, payload: dict[str, ...]) -> None:
        forward_blocked  : bool = payload.get('forward_blocked', False)
        backward_blocked : bool = payload.get('backward_blocked', False)

        speed    : int = int(payload.get('speed', 0))
        steering : int = int(payload.get('steering', 0))

        if speed > 0 and forward_blocked:
            speed = 0
        elif speed < 0 and backward_blocked:
            speed = 0

        self._apply(speed, steering)

    async def stop(self) -> None:
        self._apply(0, 0)

        self.in_left_1.value(1)
        self.in_left_2.value(1)
        self.in_right_1.value(1)
        self.in_right_2.value(1)

    def _apply(self, speed: int, steering: int) -> None:
        left_raw  : float = speed * (1.0 + steering / 100.0) if steering < 0 else speed
        right_raw : float = speed * (1.0 - steering / 100.0) if steering > 0 else speed
        factor    : float = max(abs(left_raw), abs(right_raw), 1.0)

        self._set_channel(self.pwm_left, self.in_left_1, self.in_left_2, left_raw / factor)
        self._set_channel(self.pwm_right, self.in_right_1, self.in_right_2, right_raw / factor)

    @staticmethod
    def _set_channel(pwm: PWM, in_1: Pin, in_2: Pin, value: float) -> None:
        if value > 0:
            in_1.value(1)
            in_2.value(0)
        elif value < 0:
            in_1.value(0)
            in_2.value(1)
        else:
            in_1.value(0)
            in_2.value(0)

        pwm.duty(int(min(abs(value) * 1023, 1023)))
