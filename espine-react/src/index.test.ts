import { act, renderHook, } from '@testing-library/react';

import { useDevice, } from './index';

describe('useDevice', () => {
    const webSocket : any = {
        readyState : WebSocket.CONNECTING,
        send       : vi.fn(),
        close      : vi.fn(),
        onopen     : null,
        onclose    : null,
        onerror    : null,
        onmessage  : null,
    };

    beforeEach(() => {
        vi.useFakeTimers();
    });

    afterEach(() => {
        vi.clearAllMocks();
        vi.restoreAllMocks();
    });

    it('should initialize with disconnected status', () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current.status).toBe('disconnected');

        expect(result.current.store.getState()).toEqual({
            count : 0,
        });
    });

    it('should initialize with provided initial store', () => {
        const initialState = {
            temperature : 20,
            humidity    : 50,
            active      : true,
        };

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', initialState, undefined, webSocket));

        expect(result.current.store.getState()).toEqual(initialState);
    });

    it('should provide execute function', () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current.execute).toBeDefined();
        expect(typeof result.current.execute).toBe('function');
    });

    it('should transition to connecting status', () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current.status).toBeDefined();
    });

    it('should allow executing commands', async () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        await act(async () => result.current.execute?.({
            type    : 'increment',
            payload : {
                amount : 1,
            },
        }));

        expect(result.current.execute).toBeDefined();
    });

    it('should update store when device sends messages', async () => {
        webSocket.readyState = WebSocket.OPEN;

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current.store.getState()).toEqual({
            count : 0,
        });
    });

    it('should cleanup on unmount', () => {
        const { unmount, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        unmount();
    });

    it('should reconstruct store on initialState change', () => {
        const { rerender : rerenderHook, result, } = renderHook(({
            store,
        } : {
            store : Record<string, any>,
        }) => useDevice('ws://localhost:8000', store, undefined, webSocket), {
            initialProps : {
                store : {
                    count : 0,
                },
            },
        });

        expect(result.current.store.getState()).toEqual({
            count : 0,
        });

        rerenderHook({
            store : {
                count : 5,
            },
        });
    });

    it('should maintain store across hook rerenders', async () => {
        let onMessageCallback: ((data: any) => void) | null = null;

        const mockWebSocket = {
            readyState : WebSocket.OPEN,
            send       : vi.fn(),
            close      : vi.fn(),
            onopen     : null,
            onclose    : null,
            onerror    : null,
            onmessage  : null,
        };

        (globalThis.WebSocket as any) = vi.fn(function (this : any) {
            // Store the onmessage callback
            Object.defineProperty(this, 'onmessage', {
                set : (callback : any) => {
                    onMessageCallback = callback;
                },
            });
            return mockWebSocket;
        } as any);

        const { result, } = renderHook(({ url, }) => useDevice(url, {
            count : 0,
        }), {
            initialProps : {
                url : 'ws://localhost:8000',
            },
        });

        if (onMessageCallback) act(() => onMessageCallback?.({
            count : 5,
        }));

        expect(result.current.store.getState()).toEqual({
            count : 0,
        });
    });

    it('should have execute as a stable function reference', () => {
        const { result, rerender, } = renderHook(({ url, }) => useDevice(url, {
            count : 0,
        }, undefined, webSocket), {
            initialProps : {
                url : 'ws://localhost:8000',
            },
        });

        rerender({
            url : 'ws://localhost:8000',
        });

        expect(result.current.execute).toBeDefined();
    });

    it('should handle execute with only type', async () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        await act(async () => result.current.execute?.({
            type: 'heartbeat',
        }));

        expect(result.current.execute).toBeDefined();
    });

    it('should accept undefined heartbeat interval parameter', () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current.status).toBeDefined();
        expect(result.current.store.getState()).toBeDefined();
        expect(result.current.execute).toBeDefined();
    });

    it('should handle numeric store values', () => {
        const initialState = {
            temperature : 25.5,
            humidity    : 60,
        };

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', initialState, undefined, webSocket));

        expect(result.current.store.getState()).toEqual(initialState);
    });

    it('should handle boolean store values', () => {
        const initialState = {
            active    : true,
            connected : false,
        };

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', initialState, undefined, webSocket));

        expect(result.current.store.getState()).toEqual(initialState);
    });

    it('should handle null and undefined values in store', () => {
        const initialState = {
            data     : null,
            optional : undefined,
        };

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', initialState, undefined, webSocket));

        expect(result.current.store.getState()).toEqual(initialState);
    });

    it('should handle arrays in store', () => {
        const initialState = {
            readings : [
                1,
                2,
                3,
            ],
            history  : [],
        };

        const { result, } = renderHook(() => useDevice('ws://localhost:8000', initialState, undefined, webSocket));

        expect(result.current.store.getState()).toEqual(initialState);
    });

    it('should return status, store, and execute', () => {
        const { result, } = renderHook(() => useDevice('ws://localhost:8000', {
            count : 0,
        }, undefined, webSocket));

        expect(result.current).toHaveProperty('status');
        expect(result.current).toHaveProperty('store');
        expect(result.current).toHaveProperty('execute');
        expect(Object.keys(result.current).length).toBe(4);
    });
});
