from asyncio import gather, sleep
from json import loads

from microdot import Microdot
from microdot.websocket import WebSocket, with_websocket

from espinenode.configs import ENVIRONMENT
from espinenode.command_dispatcher import CommandDispatcher
from espinenode.utils.logging import log_debug, log_error


class DeviceController:
    def __init__(self, dispatcher: CommandDispatcher):
        self.dispatcher = dispatcher
        self.app        = Microdot()

        self._setup_routes()

    def _setup_routes(self) -> None:
        @self.app.route('/health')
        async def health(request):
            return {
                'status'      : 'ok',
                'environment' : ENVIRONMENT,
            }, 200

        @self.app.route('/ws')
        @with_websocket
        async def command_ws(request, ws: WebSocket) -> None:
            log_debug('WebSocket connection established')

            async def incoming() -> None:
                while True:
                    message = await ws.receive()
                    if message is None:
                        break

                    if isinstance(message, str):
                        try:
                            await self.dispatcher.dispatch(loads(message))
                        # pylint: disable=broad-except
                        except Exception as e:
                            log_error(e)
                    else:
                        try:
                            await self.dispatcher.consume(memoryview(message))
                        # pylint: disable=broad-except
                        except Exception as e:
                            log_error(e)

            async def outgoing() -> None:
                while True:
                    data = await self.dispatcher.send_queue.get()

                    await ws.send(data, WebSocket.BINARY)

                    await sleep(0)

            await gather(incoming(), outgoing())

    async def start(self, host: str = '0.0.0.0', port: int = 80) -> None:
        log_debug(f'Starting DeviceController on {host}:{port}')

        await self.app.start_server(host=host, port=port)
