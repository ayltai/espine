import { createDeviceStore, } from './DeviceStore';

describe('DeviceStore', () => {
    describe('createDeviceStore', () => {
        it('should create a store with initial state', () => {
            const initialState = {
                temperature : 20,
                humidity    : 50,
            };

            const store = createDeviceStore(initialState);

            expect(store.getState()).toEqual(initialState);
        });

        it('should return the current state via getState', () => {
            const state = {
                count : 0,
            };

            const store = createDeviceStore(state);

            expect(store.getState()).toBe(state);
        });

        it('should update state with a patch', () => {
            const store = createDeviceStore({
                a : 1,
                b : 2,
            });

            store.update({
                a : 10,
            });

            expect(store.getState()).toEqual({
                a : 10,
                b : 2,
            });
        });

        it('should merge patch with existing state', () => {
            const store = createDeviceStore({
                name   : 'device',
                status : 'idle',
                value  : 42,
            });

            store.update({
                status : 'active',
            });

            expect(store.getState()).toEqual({
                name   : 'device',
                status : 'active',
                value  : 42,
            });
        });

        it('should allow adding a listener via subscribe', () => {
            const store = createDeviceStore({
                count : 0,
            });

            const listener = vi.fn();

            store.subscribe(listener);

            store.update({
                count : 1,
            });

            expect(listener).toHaveBeenCalledWith({
                count : 1,
            });
        });

        it('should call all listeners when state is updated', () => {
            const store = createDeviceStore({
                value : 0,
            });

            const listener1 = vi.fn();
            const listener2 = vi.fn();

            store.subscribe(listener1);
            store.subscribe(listener2);

            store.update({
                value : 5,
            });

            expect(listener1).toHaveBeenCalledWith({
                value : 5,
            });

            expect(listener2).toHaveBeenCalledWith({
                value : 5,
            });
        });

        it('should return an unsubscribe function', () => {
            const store = createDeviceStore({
                count : 0,
            });

            const listener = vi.fn();

            const unsubscribe = store.subscribe(listener);

            store.update({
                count : 1,
            });

            expect(listener).toHaveBeenCalledTimes(1);

            unsubscribe();

            store.update({
                count : 2,
            });

            expect(listener).toHaveBeenCalledTimes(1);
        });

        it('should not call unsubscribed listeners', () => {
            const store = createDeviceStore({
                x : 1,
            });

            const listener1 = vi.fn();
            const listener2 = vi.fn();

            const unsub1 = store.subscribe(listener1);
            store.subscribe(listener2);

            unsub1();
            store.update({
                x : 2,
            });

            expect(listener1).not.toHaveBeenCalled();

            expect(listener2).toHaveBeenCalledWith({
                x : 2,
            });
        });

        it('should support multiple subscriptions and unsubscriptions', () => {
            const store = createDeviceStore({
                num : 0,
            });

            const listener1 = vi.fn();
            const listener2 = vi.fn();
            const listener3 = vi.fn();

            const unsub1 = store.subscribe(listener1);
            const unsub2 = store.subscribe(listener2);
            store.subscribe(listener3);

            store.update({
                num : 1,
            });

            expect(listener1).toHaveBeenCalledTimes(1);
            expect(listener2).toHaveBeenCalledTimes(1);
            expect(listener3).toHaveBeenCalledTimes(1);

            unsub1();
            unsub2();

            store.update({
                num : 2,
            });

            expect(listener1).toHaveBeenCalledTimes(1);
            expect(listener2).toHaveBeenCalledTimes(1);
            expect(listener3).toHaveBeenCalledTimes(2);
        });

        it('should update listeners with the new state', () => {
            const store = createDeviceStore({
                temp : 20,
            });

            const listener = vi.fn();

            store.subscribe(listener);

            store.update({
                temp : 25,
            });

            expect(listener).toHaveBeenCalledWith({
                temp : 25,
            });

            store.update({
                temp : 30,
            });

            expect(listener).toHaveBeenCalledWith({
                temp : 30,
            });
        });

        it('should handle empty patch', () => {
            const store = createDeviceStore({
                a : 1,
                b : 2,
            });

            const listener = vi.fn();

            store.subscribe(listener);
            store.update({
                a : 3,
            });

            expect(store.getState()).toEqual({
                a : 3,
                b : 2,
            });

            expect(listener).toHaveBeenCalledWith({
                a : 3,
                b : 2,
            });
        });

        it('should support nested object state', () => {
            const store = createDeviceStore({
                device : {
                    name   : 'esp32',
                    active : true,
                },
                stats  : {
                    uptime : 3600,
                },
            });

            store.update({
                device : {
                    name   : 'esp32',
                    active : false,
                },
            });

            expect(store.getState()).toEqual({
                device : {
                    name   : 'esp32',
                    active : false,
                },
                stats  : {
                    uptime : 3600,
                },
            });
        });
    });
});
