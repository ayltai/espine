from asyncio import sleep

from espinenode.configs import ENVIRONMENT, SIGNAL_TIMEOUT
from espinenode.handlers.base_handler import BaseHandler
from espinenode.utils.logging import log_debug, log_error
from espinenode.utils.queue import Queue

if ENVIRONMENT == 'esp32':
    # pylint: disable=no-name-in-module
    from time import ticks_diff, ticks_ms
else:
    from time import time

    def ticks_ms() -> int:
        return int(time() * 1000)

    def ticks_diff(a: int, b: int) -> int:
        return a - b


class CommandDispatcher:
    def __init__(self, timeout: int = SIGNAL_TIMEOUT):
        self.timeout          : int                          = timeout
        self.registry         : dict[str, list[BaseHandler]] = {}
        self.is_active        : bool                         = True
        self.last_signal_time : int                          = ticks_ms()

        self.send_queue : Queue = Queue()

    def register(self, capability: str, handler: BaseHandler) -> None:
        if capability in self.registry:
            self.registry[capability].append(handler)
        else:
            self.registry[capability] = [handler]

    async def dispatch(self, command: dict[str, ...]) -> None:
        self.last_signal_time = ticks_ms()
        self.is_active        = True

        if 'type' in command:
            type : str = command.get('type')
            if type == 'heartbeat':
                return

            if type == 'connection_closed':
                await self._failsafe()
                return

            if type in self.registry:
                for handler in self.registry[type]:
                    try:
                        await handler.handle(command.get('payload'))
                    # pylint: disable=broad-except
                    except Exception as e:
                        log_error(e)
            else:
                log_debug(f'No handler registered for command type: {type}')

    async def consume(self, data: memoryview) -> None:
        pass

    async def produce(self, data: memoryview) -> None:
        self.send_queue.put_nowait(data)

    async def start(self) -> None:
        while True:
            now: int = ticks_ms()

            if self.is_active and ticks_diff(now, self.last_signal_time) > self.timeout:
                log_debug(f'No signal received for {self.timeout} ms. Triggering failsafe.')

                self.is_active = False

                await self._failsafe()

            await sleep(0.2)

    async def _failsafe(self) -> None:
        for handlers in self.registry.values():
            for handler in handlers:
                try:
                    await handler.stop()
                # pylint: disable=broad-except
                except Exception as e:
                    log_error(e)
