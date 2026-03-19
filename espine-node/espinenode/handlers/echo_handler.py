from espinenode.handlers.base_handler import BaseHandler


class EchoHandler(BaseHandler):
    async def handle(self, payload: dict[str, ...]) -> None:
        print(f'EchoHandler received payload: {payload}')

    async def stop(self) -> None:
        print('EchoHandler stopping')
