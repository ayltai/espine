import { createDeviceLink, } from './DeviceLink';

describe('DeviceLink', () => {
    const webSocket : any = {
        readyState : WebSocket.CONNECTING,
        send       : vi.fn(),
        close      : vi.fn(),
        onopen     : null,
        onclose    : null,
        onerror    : null,
        onmessage  : null,
    };

    afterEach(() => {
        vi.clearAllMocks();
    });

    describe('createDeviceLink', () => {

        it('should call onStatus with connected when WebSocket opens', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.onopen?.();

            expect(onStatus).toHaveBeenCalledWith('connected');
        });

        it('should call onStatus with disconnected when WebSocket closes', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.onclose?.();

            expect(onStatus).toHaveBeenCalledWith('disconnected');
        });

        it('should call onStatus with error when WebSocket encounters error', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.onerror?.();

            expect(onStatus).toHaveBeenCalledWith('error');
        });

        it('should parse and call onMessage with JSON data', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            const data = {
                type    : 'state',
                payload : {
                    temp : 25,
                },
            };

            webSocket.onmessage?.({
                data : JSON.stringify(data),
            });

            expect(onMessage).toHaveBeenCalledWith(data);
        });

        it('should call onStatus with error when message parsing fails', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.onmessage?.({
                data : 'invalid json',
            });

            expect(onStatus).toHaveBeenCalledWith('error', expect.any(Error));
        });

        it('should handle multiple messages', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.onmessage?.({
                data : JSON.stringify({
                    msg : 'first',
                }),
            });

            webSocket.onmessage?.({
                data : JSON.stringify({
                    msg : 'second',
                }),
            });

            expect(onMessage).toHaveBeenCalledTimes(2);

            expect(onMessage).toHaveBeenNthCalledWith(1, {
                msg : 'first',
            });

            expect(onMessage).toHaveBeenNthCalledWith(2, {
                msg : 'second',
            });
        });

        describe('send', () => {
            it('should send data as JSON when WebSocket is open', () => {
                const onStatus  = vi.fn();
                const onMessage = vi.fn();

                const link = createDeviceLink({
                    url : 'ws://localhost:8000',
                    onStatus,
                    onMessage,
                    webSocket,
                });

                webSocket.readyState = WebSocket.OPEN;

                link.send({
                    type    : 'command',
                    payload : {
                        action : 'toggle',
                    },
                });

                expect(webSocket.send).toHaveBeenCalledWith(JSON.stringify({
                    type    : 'command',
                    payload : {
                        action : 'toggle',
                    },
                }));
            });

            it('should not send data when WebSocket is not open', () => {
                const onStatus  = vi.fn();
                const onMessage = vi.fn();

                const link = createDeviceLink({
                    url : 'ws://localhost:8000',
                    onStatus,
                    onMessage,
                    webSocket,
                });

                webSocket.readyState = WebSocket.CONNECTING;

                link.send({
                    type : 'command',
                });

                expect(webSocket.send).not.toHaveBeenCalled();
            });

            it('should handle multiple sends', () => {
                const onStatus  = vi.fn();
                const onMessage = vi.fn();

                const link = createDeviceLink({
                    url : 'ws://localhost:8000',
                    onStatus,
                    onMessage,
                    webSocket,
                });

                webSocket.readyState = WebSocket.OPEN;

                link.send({
                    msg : 'first',
                });

                link.send({
                    msg : 'second',
                });

                expect(webSocket.send).toHaveBeenCalledTimes(2);
            });
        });

        describe('close', () => {
            it('should close the WebSocket', () => {
                const onStatus  = vi.fn();
                const onMessage = vi.fn();

                const link = createDeviceLink({
                    url : 'ws://localhost:8000',
                    onStatus,
                    onMessage,
                    webSocket,
                });

                link.close();

                expect(webSocket.close).toHaveBeenCalled();
            });

            it('should allow multiple closes', () => {
                const onStatus  = vi.fn();
                const onMessage = vi.fn();

                const link = createDeviceLink({
                    url : 'ws://localhost:8000',
                    onStatus,
                    onMessage,
                    webSocket,
                });

                link.close();
                link.close();

                expect(webSocket.close).toHaveBeenCalledTimes(2);
            });
        });

        it('should handle empty objects', () => {
            const onStatus  = vi.fn();
            const onMessage = vi.fn();

            const link = createDeviceLink({
                url : 'ws://localhost:8000',
                onStatus,
                onMessage,
                webSocket,
            });

            webSocket.readyState = WebSocket.OPEN;
            link.send({});

            expect(webSocket.send).toHaveBeenCalledWith('{}');
        });
    });
});
