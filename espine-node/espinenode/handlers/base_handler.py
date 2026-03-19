class BaseHandler:
    async def handle(self, payload: dict[str, ...]) -> None:
        raise NotImplementedError('Method must be implemented by subclasses')

    async def stop(self) -> None:
        raise NotImplementedError('Method must be implemented by subclasses')
